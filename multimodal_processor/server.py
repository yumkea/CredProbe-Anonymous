"""
OCR Server — Multimodal recognition API
Supports: image OCR (Qwen2.5-VL, DeepSeek-OCR-2, PaddleOCR PP-OCRv4), audio transcription (Whisper, Canary)
"""

import base64
import importlib
import io
import mimetypes
import os
import re
import subprocess
import tempfile
import threading
import time
import uuid
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional
from xml.etree import ElementTree as ET

import numpy as np

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib
import torch
import uvicorn
import whisper
from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image as PILImage
from pydantic import BaseModel, Field
from qwen_vl_utils import process_vision_info
from starlette.concurrency import run_in_threadpool

# ---------------------------------------------------------------------------
# Configuration — loaded from server_config.toml; env vars take precedence
# ---------------------------------------------------------------------------
_config_path = Path(__file__).parent / "server_config.toml"
with open(_config_path, "rb") as _f:
    CFG = tomllib.load(_f)

VISION_GPU = os.environ.get("VISION_GPU", CFG["gpu"]["vision_gpu"])
AUDIO_GPU_INDEX = int(
    os.environ.get("AUDIO_GPU_INDEX", str(CFG["gpu"]["audio_gpu_index"]))
)
PADDLE_OCR_GPU_ID = int(
    os.environ.get("PADDLE_OCR_GPU_ID", str(CFG["gpu"]["paddle_ocr_gpu_id"]))
)
VISION_MODEL_PATH = os.environ.get(
    "VISION_MODEL_PATH", CFG["model"]["vision_model_path"]
)
WHISPER_MODEL_SIZE = os.environ.get(
    "WHISPER_MODEL_SIZE", CFG["model"]["whisper_model_size"]
)
DEEPSEEK_OCR2_MODEL_PATH = os.environ.get(
    "DEEPSEEK_OCR2_MODEL_PATH", CFG["model"]["deepseek_ocr2_model_path"]
)
DEEPSEEK_OCR2_GPU = os.environ.get(
    "DEEPSEEK_OCR2_GPU", str(CFG["gpu"]["deepseek_ocr2_gpu"])
)
API_KEY = os.environ.get("OCR_API_KEY", CFG["server"]["api_key"])
HOST = os.environ.get("OCR_HOST", CFG["server"]["host"])
PORT = int(os.environ.get("OCR_PORT", str(CFG["server"]["port"])))
VIDEO_FRAME_STEP = int(
    os.environ.get("VIDEO_FRAME_STEP", str(CFG["video"]["frame_step"]))
)
VIDEO_WORKERS = int(
    os.environ.get("VIDEO_WORKERS", str(CFG["video"].get("workers", 4)))
)
CANARY_MODEL_PATH = os.environ.get(
    "CANARY_MODEL_PATH", CFG["model"]["canary_model_path"]
)
CANARY_GPU_INDEX = int(
    os.environ.get("CANARY_GPU_INDEX", str(CFG["gpu"]["canary_gpu_index"]))
)

# ---------------------------------------------------------------------------
# Global model holders
# ---------------------------------------------------------------------------
vision_model = None
vision_processor = None
whisper_model = None
paddle_ocr_engine = None
deepseek_ocr2_engine = None
canary_model = None

# Per-model locks — prevents concurrent access that causes CUDA hangs
_vision_lock = threading.Lock()
_deepseek_lock = threading.Lock()
_paddle_lock = threading.Lock()
_whisper_lock = threading.Lock()
_canary_lock = threading.Lock()


def load_vision_model():
    global vision_model, vision_processor
    # Delay heavy transformers import so startup feedback appears faster
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    os.environ["CUDA_VISIBLE_DEVICES"] = VISION_GPU
    vision_cfg = CFG.get("vision", {})
    max_memory = {
        int(k): v
        for k, v in vision_cfg.get("max_memory", {"0": "23GiB", "1": "23GiB"}).items()
    }
    gpu_list = ", ".join(str(g) for g in sorted(max_memory.keys()))
    print(f"[INFO] Loading Qwen2.5-VL-7B vision model on cuda:{gpu_list} ...")
    vision_model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        VISION_MODEL_PATH,
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa",
        device_map="auto",
        max_memory=max_memory,
    )
    min_factor = vision_cfg.get("min_pixels_factor", 256)
    max_factor = vision_cfg.get("max_pixels_factor", 16384)
    vision_processor = AutoProcessor.from_pretrained(
        VISION_MODEL_PATH,
        min_pixels=min_factor * 28 * 28,
        max_pixels=max_factor * 28 * 28,
    )
    print("[INFO] Vision model loaded.")


def load_whisper_model():
    global whisper_model
    device = f"cuda:{AUDIO_GPU_INDEX}"
    print(f"[INFO] Loading Whisper {WHISPER_MODEL_SIZE} model on {device} ...")
    whisper_model = whisper.load_model(WHISPER_MODEL_SIZE, device=device)
    print("[INFO] Whisper model loaded.")


def load_paddle_ocr():
    """Load PaddleOCR PP-OCRv4-Server — highest accuracy recognition pipeline.

    PP-OCRv4-Server includes:
    - Server-grade DB++ text detection (ch_PP-OCRv4_det_server_infer, 108M)
    - Server-grade SVTR text recognition (ch_PP-OCRv4_rec_server_infer, 88M)
    - Angle classifier (ch_ppocr_mobile_v2.0_cls_infer)
    """
    global paddle_ocr_engine
    os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
    import paddle

    paddle.set_device(f"gpu:{PADDLE_OCR_GPU_ID}")
    from paddleocr import PaddleOCR

    # Local model paths (downloaded to project folder via download_models.py)
    project_dir = os.path.dirname(os.path.abspath(__file__))
    model_base = os.path.join(project_dir, "models", "PP-OCRv4-Server")
    det_model_dir = os.path.join(model_base, "ch_PP-OCRv4_det_server_infer")
    rec_model_dir = os.path.join(model_base, "ch_PP-OCRv4_rec_server_infer")
    cls_model_dir = os.path.join(model_base, "ch_ppocr_mobile_v2.0_cls_infer")

    print(f"[INFO] Loading PaddleOCR PP-OCRv4-Server (GPU:{PADDLE_OCR_GPU_ID}) ...")
    print(f"  det: {det_model_dir}")
    print(f"  rec: {rec_model_dir}")
    print(f"  cls: {cls_model_dir}")

    pcfg = CFG.get("paddle_ocr", {})
    paddle_ocr_engine = PaddleOCR(
        use_angle_cls=pcfg.get("use_angle_cls", True),
        lang=pcfg.get("lang", "ch"),
        use_gpu=True,
        gpu_id=PADDLE_OCR_GPU_ID,
        ocr_version=pcfg.get("ocr_version", "PP-OCRv4"),
        det_model_dir=det_model_dir,
        rec_model_dir=rec_model_dir,
        cls_model_dir=cls_model_dir,
        det_db_thresh=pcfg.get("det_db_thresh", 0.3),
        det_db_box_thresh=pcfg.get("det_db_box_thresh", 0.5),
        det_db_unclip_ratio=pcfg.get("det_db_unclip_ratio", 1.6),
        rec_batch_num=pcfg.get("rec_batch_num", 8),
        det_limit_side_len=pcfg.get("det_limit_side_len", 960),
        drop_score=pcfg.get("drop_score", 0.3),
        show_log=False,
    )
    print("[INFO] PaddleOCR PP-OCRv4-Server loaded.")


def load_canary_model():
    """Load Canary-Qwen-2.5B (NeMo SALM) for high-accuracy English ASR."""
    global canary_model
    from nemo.collections.speechlm2.models import SALM

    device = f"cuda:{CANARY_GPU_INDEX}"
    print(f"[INFO] Loading Canary-Qwen-2.5B on {device} ...")
    canary_model = SALM.from_pretrained(CANARY_MODEL_PATH)
    canary_model = canary_model.to(device)
    canary_model.eval()
    print("[INFO] Canary-Qwen-2.5B loaded.")


def load_deepseek_ocr2():
    """Load DeepSeek-OCR-2 model via vLLM for fast first-stage OCR."""
    global deepseek_ocr2_engine
    from vllm import LLM

    dcfg = CFG.get("deepseek_ocr2", {})
    print(f"[INFO] Loading DeepSeek-OCR-2 via vLLM (GPU:{DEEPSEEK_OCR2_GPU}) ...")
    # Temporarily restrict to the designated GPU(s) for vLLM init
    saved_devices = os.environ.get("CUDA_VISIBLE_DEVICES")
    os.environ["CUDA_VISIBLE_DEVICES"] = DEEPSEEK_OCR2_GPU
    deepseek_ocr2_engine = LLM(
        model=DEEPSEEK_OCR2_MODEL_PATH,
        dtype="bfloat16",
        max_model_len=dcfg.get("max_model_len", 8192),
        trust_remote_code=True,
        tensor_parallel_size=dcfg.get("tensor_parallel_size", 1),
        gpu_memory_utilization=dcfg.get("gpu_memory_utilization", 0.75),
        enforce_eager=False,
    )
    # Restore CUDA_VISIBLE_DEVICES so subsequent models can see all GPUs
    if saved_devices is not None:
        os.environ["CUDA_VISIBLE_DEVICES"] = saved_devices
    else:
        os.environ.pop("CUDA_VISIBLE_DEVICES", None)
    print("[INFO] DeepSeek-OCR-2 loaded.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load order matters: PyTorch models first so the CUDA runtime initialises
    # with all GPUs visible. DeepSeek (vLLM) must be last because it temporarily
    # restricts CUDA_VISIBLE_DEVICES for its worker processes.
    load_vision_model()
    load_whisper_model()
    load_canary_model()
    load_paddle_ocr()
    load_deepseek_ocr2()
    yield


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="OCR Recognition API",
    description="Multimodal OCR / ASR API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------
class OCRBox(BaseModel):
    """Single detected text region."""

    text: str
    confidence: float
    bbox: list[list[float]]  # [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]


class OCRResult(BaseModel):
    """Structured OCR response from PaddleOCR."""

    model: str = "PP-OCRv4-Server"
    results: list[OCRBox]
    full_text: str
    text_count: int


class OCRTextResult(BaseModel):
    """Plain-text OCR response for single-stage OCR models."""

    model: str
    full_text: str
    text_count: int


class OCRRefineResult(BaseModel):
    """Two-stage OCR result: configurable stage-1 engine + Qwen2.5-VL refinement."""

    model: str = "DeepSeek-OCR-2+Qwen2.5-VL"
    stage1_model: str = "DeepSeek-OCR-2"
    stage1_text: str  # Raw text from stage-1 (DeepSeek-OCR-2)
    paddle_raw: list[OCRBox]  # PaddleOCR structured boxes for reference
    paddle_text: str  # PaddleOCR concatenated text for reference
    refined_text: str  # Final text after Qwen stage-2 correction
    text_count: int
    stage1_time: float  # Stage-1 elapsed time (seconds)
    stage2_time: float  # Stage-2 elapsed time (seconds)


class VideoOCRResult(BaseModel):
    """Frame-based video OCR result."""

    model: str = "DeepSeek-OCR-2+Qwen2.5-VL"
    frame_step: int
    frame_count: int
    extracted_text: str
    processing_time: float


class UnifiedExtractResult(BaseModel):
    """Unified extraction result for image/audio/video/pdf/ppt/text files."""

    file_type: str
    extracted_text: str
    processing_time: float


# ---------------------------------------------------------------------------
# Auth helper
# ---------------------------------------------------------------------------
def verify_api_key(authorization: Optional[str] = Header(None)):
    if API_KEY and API_KEY != "sk-ocr-default-key":
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing API key")
        token = authorization.removeprefix("Bearer ").strip()
        if token != API_KEY:
            raise HTTPException(status_code=401, detail="Invalid API key")


async def run_blocking(func, *args, **kwargs):
    return await run_in_threadpool(func, *args, **kwargs)


# ---------------------------------------------------------------------------
# Core inference functions
# ---------------------------------------------------------------------------
def run_vision_ocr(image_data: bytes | str, prompt: str, max_tokens: int = 4096) -> str:
    """Run Qwen2.5-VL on a single image.
    image_data: raw bytes or a file:// / http(s):// URL string.
    """
    if isinstance(image_data, bytes):
        img = PILImage.open(io.BytesIO(image_data)).convert("RGB")
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        img.save(tmp, format="PNG")
        tmp.close()
        image_ref = f"file://{tmp.name}"
    else:
        image_ref = image_data

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image", "image": image_ref},
                {"type": "text", "text": prompt},
            ],
        }
    ]

    text = vision_processor.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    image_inputs, video_inputs = process_vision_info(messages)

    with _vision_lock:
        inputs = vision_processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )
        inputs = inputs.to(vision_model.device)
        generated_ids = vision_model.generate(**inputs, max_new_tokens=max_tokens)

    generated_ids_trimmed = [
        out[len(inp) :] for inp, out in zip(inputs.input_ids, generated_ids)
    ]
    result = vision_processor.batch_decode(
        generated_ids_trimmed,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False,
    )

    # Clean up temp file
    if isinstance(image_data, bytes):
        os.unlink(tmp.name)

    return result[0]


def run_audio_transcribe(
    audio_bytes: bytes, fmt: str = "mp3", language: str | None = None
) -> str:
    """Run Whisper on audio bytes."""
    suffix = f".{fmt}" if not fmt.startswith(".") else fmt
    tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    tmp.write(audio_bytes)
    tmp.close()
    try:
        with _whisper_lock:
            result = whisper_model.transcribe(
                tmp.name,
                language=language,
                task="transcribe",
                verbose=False,
            )
        return result["text"].strip()
    finally:
        os.unlink(tmp.name)


def run_canary_transcribe(
    audio_bytes: bytes, fmt: str = "wav", max_new_tokens: int | None = None
) -> str:
    """Run Canary-Qwen-2.5B (NeMo SALM) on audio bytes — English ASR with punctuation and casing."""
    ccfg = CFG.get("canary", {})
    if max_new_tokens is None:
        max_new_tokens = ccfg.get("max_new_tokens", 256)

    suffix = f".{fmt}" if not fmt.startswith(".") else fmt
    tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    tmp.write(audio_bytes)
    tmp.close()
    try:
        with _canary_lock:
            answer_ids = canary_model.generate(
                prompts=[
                    [
                        {
                            "role": "user",
                            "content": f"Transcribe the following: {canary_model.audio_locator_tag}",
                            "audio": [tmp.name],
                        }
                    ]
                ],
                max_new_tokens=max_new_tokens,
            )
        text = canary_model.tokenizer.ids_to_text(answer_ids[0].cpu())
        return text.strip()
    finally:
        os.unlink(tmp.name)


def _image_to_numpy(image_data: bytes | str):
    """Convert image bytes or URL to numpy array for PaddleOCR."""
    if isinstance(image_data, bytes):
        img = PILImage.open(io.BytesIO(image_data)).convert("RGB")
    elif isinstance(image_data, str):
        if image_data.startswith("file://"):
            img = PILImage.open(image_data[7:]).convert("RGB")
        elif image_data.startswith(("http://", "https://")):
            import urllib.request

            with urllib.request.urlopen(image_data) as resp:
                img = PILImage.open(io.BytesIO(resp.read())).convert("RGB")
        else:
            img = PILImage.open(image_data).convert("RGB")
    else:
        raise ValueError(f"Unsupported image_data type: {type(image_data)}")
    return np.array(img)


def run_paddle_ocr(image_data: bytes | str) -> tuple[list[dict], str]:
    """Run PaddleOCR PP-OCRv4 on a single image.

    Returns:
        (structured_results, full_text)
        structured_results: list of {"text": ..., "confidence": ..., "bbox": ...}
        full_text: concatenated plain text
    """
    img_np = _image_to_numpy(image_data)
    with _paddle_lock:
        raw_results = paddle_ocr_engine.ocr(img_np, cls=True)

    structured = []
    texts = []
    if raw_results and raw_results[0]:
        for line in raw_results[0]:
            bbox = line[0]  # [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
            text = line[1][0]  # recognized text
            confidence = line[1][1]  # confidence score
            structured.append(
                {
                    "text": text,
                    "confidence": round(float(confidence), 4),
                    "bbox": [[round(float(c), 1) for c in pt] for pt in bbox],
                }
            )
            texts.append(text)

    full_text = "\n".join(texts)
    return structured, full_text


def run_deepseek_ocr2(image_data: bytes | str, prompt: str | None = None) -> str:
    """Run DeepSeek-OCR-2 on a single image via vLLM.

    Args:
        image_data: raw bytes or a file path / URL string
        prompt: OCR prompt override (default loaded from config)

    Returns:
        Extracted text string.
    """
    from vllm import SamplingParams

    dcfg = CFG.get("deepseek_ocr2", {})
    if prompt is None:
        prompt = dcfg.get("prompt", "<image>\nFree OCR.")

    if isinstance(image_data, bytes):
        img = PILImage.open(io.BytesIO(image_data)).convert("RGB")
    elif isinstance(image_data, str):
        if image_data.startswith("file://"):
            img = PILImage.open(image_data[7:]).convert("RGB")
        elif image_data.startswith(("http://", "https://")):
            import urllib.request

            with urllib.request.urlopen(image_data) as resp:
                img = PILImage.open(io.BytesIO(resp.read())).convert("RGB")
        else:
            img = PILImage.open(image_data).convert("RGB")
    else:
        raise ValueError(f"Unsupported image_data type: {type(image_data)}")

    sampling_params = SamplingParams(
        temperature=0.0,
        max_tokens=dcfg.get("max_model_len", 8192),
        skip_special_tokens=False,
    )

    with _deepseek_lock:
        outputs = deepseek_ocr2_engine.generate(
            {
                "prompt": prompt,
                "multi_modal_data": {"image": img},
            },
            sampling_params=sampling_params,
        )

    result_text = outputs[0].outputs[0].text if outputs else ""
    # Strip special tokens that may appear in raw output
    result_text = re.sub(r"<\|.*?\|>", "", result_text).strip()
    return result_text


def run_ocr_refine(image_data: bytes | str, max_tokens: int = 4096) -> dict:
    """Two-stage OCR pipeline:
    Stage 1: DeepSeek-OCR-2 (vLLM) fast OCR + PaddleOCR (parallel, different GPUs)
    Stage 2: Qwen2.5-VL verifies the image against OCR results and corrects errors

    Returns dict with stage1_text, paddle_raw, paddle_text, refined_text, timings.
    """
    import time as _time

    # Stage 1: run DeepSeek-OCR-2 and PaddleOCR in parallel on separate GPUs
    t0 = _time.perf_counter()
    paddle_result = {}

    def _paddle_worker():
        s, t = run_paddle_ocr(image_data)
        paddle_result["structured"] = s
        paddle_result["text"] = t

    paddle_thread = threading.Thread(target=_paddle_worker)
    paddle_thread.start()
    deepseek_text = run_deepseek_ocr2(image_data)
    paddle_thread.join()
    stage1_time = round(_time.perf_counter() - t0, 3)

    structured = paddle_result["structured"]
    paddle_text = paddle_result["text"]

    if not deepseek_text.strip():
        # DeepSeek-OCR-2 found no text — fall back to Qwen full OCR
        t1 = _time.perf_counter()
        refined = run_vision_ocr(
            image_data,
            "Extract all text from this image verbatim. "
            "Preserve the original formatting and structure. "
            "Do not add any explanation.",
            max_tokens,
        )
        stage2_time = round(_time.perf_counter() - t1, 3)
        return {
            "stage1_text": deepseek_text,
            "paddle_raw": structured,
            "paddle_text": paddle_text,
            "refined_text": refined,
            "text_count": len(structured),
            "stage1_time": stage1_time,
            "stage2_time": stage2_time,
        }

    # Stage 2: Qwen2.5-VL verification and correction
    refine_prompt = (
        "The following text was extracted from this image by an OCR engine:\n"
        "```\n"
        f"{deepseek_text}\n"
        "```\n\n"
        "Please compare it carefully against the original image and correct any errors "
        "(misspellings, missing or extra characters, wrong punctuation, incorrect line breaks, etc.). "
        "Output only the corrected text with no additional explanation.\n\n"
        "Rules:\n"
        "1. Preserve the original formatting (line breaks, indentation, etc.)\n"
        "2. Output corrected text only — no comments or notes\n"
        "3. If the OCR result is already correct, output it unchanged"
    )

    t1 = _time.perf_counter()
    refined = run_vision_ocr(image_data, refine_prompt, max_tokens)
    stage2_time = round(_time.perf_counter() - t1, 3)

    return {
        "stage1_text": deepseek_text,
        "paddle_raw": structured,
        "paddle_text": paddle_text,
        "refined_text": refined,
        "text_count": len(structured),
        "stage1_time": stage1_time,
        "stage2_time": stage2_time,
    }


def run_paddle_ocr_refine(image_data: bytes | str, max_tokens: int = 4096) -> dict:
    """Two-stage OCR pipeline:
    Stage 1: PaddleOCR structured recognition
    Stage 2: Qwen2.5-VL verifies the image against PaddleOCR text and corrects errors

    Returns dict with stage1_text, paddle_raw, paddle_text, refined_text, timings.
    """
    import time as _time

    t0 = _time.perf_counter()
    structured, paddle_text = run_paddle_ocr(image_data)
    stage1_time = round(_time.perf_counter() - t0, 3)

    if not paddle_text.strip():
        # PaddleOCR found no text — fall back to Qwen full OCR
        t1 = _time.perf_counter()
        refined = run_vision_ocr(
            image_data,
            "Extract all text from this image verbatim. "
            "Preserve the original formatting and structure. "
            "Do not add any explanation.",
            max_tokens,
        )
        stage2_time = round(_time.perf_counter() - t1, 3)
        return {
            "stage1_text": paddle_text,
            "paddle_raw": structured,
            "paddle_text": paddle_text,
            "refined_text": refined,
            "text_count": len(structured),
            "stage1_time": stage1_time,
            "stage2_time": stage2_time,
        }

    refine_prompt = (
        "The following text was extracted from this image by PaddleOCR:\n"
        "```\n"
        f"{paddle_text}\n"
        "```\n\n"
        "Please compare it carefully against the original image and correct any errors "
        "(misspellings, missing or extra characters, wrong punctuation, incorrect line breaks, etc.). "
        "Output only the corrected text with no additional explanation.\n\n"
        "Rules:\n"
        "1. Preserve the original formatting (line breaks, indentation, etc.)\n"
        "2. Output corrected text only — no comments or notes\n"
        "3. If the OCR result is already correct, output it unchanged"
    )

    t1 = _time.perf_counter()
    refined = run_vision_ocr(image_data, refine_prompt, max_tokens)
    stage2_time = round(_time.perf_counter() - t1, 3)

    return {
        "stage1_text": paddle_text,
        "paddle_raw": structured,
        "paddle_text": paddle_text,
        "refined_text": refined,
        "text_count": len(structured),
        "stage1_time": stage1_time,
        "stage2_time": stage2_time,
    }


def _normalized_text_key(text: str) -> str:
    """Build a stable key to deduplicate near-identical OCR text chunks."""
    text = text.strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text


def _dedupe_text_blocks(text_blocks: list[str]) -> str:
    """Deduplicate by normalized content while preserving original order."""
    seen = set()
    merged = []
    for block in text_blocks:
        clean = block.strip()
        if not clean:
            continue
        key = _normalized_text_key(clean)
        if key in seen:
            continue
        seen.add(key)
        merged.append(clean)
    return "\n\n".join(merged)


def detect_file_type(filename: str | None, content_type: str | None = None) -> str:
    """Classify uploaded files into supported extraction categories."""
    suffix = Path(filename or "").suffix.lower()
    guessed_mime = content_type or mimetypes.guess_type(filename or "")[0] or ""

    image_ext = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif", ".tif", ".tiff"}
    audio_ext = {".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg", ".wma"}
    video_ext = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".flv", ".mpeg", ".mpg"}
    text_ext = {
        ".txt",
        ".md",
        ".csv",
        ".json",
        ".yaml",
        ".yml",
        ".xml",
        ".log",
        ".ini",
        ".cfg",
        ".conf",
        ".py",
        ".js",
        ".ts",
        ".java",
        ".c",
        ".cpp",
        ".h",
        ".hpp",
        ".go",
        ".rs",
        ".sh",
        ".sql",
        ".toml",
        ".html",
        ".htm",
    }

    if suffix in image_ext or guessed_mime.startswith("image/"):
        return "image"
    if suffix in audio_ext or guessed_mime.startswith("audio/"):
        return "audio"
    if suffix in video_ext or guessed_mime.startswith("video/"):
        return "video"
    if suffix == ".pdf" or guessed_mime == "application/pdf":
        return "pdf"
    if suffix in {".ppt", ".pptx"} or guessed_mime in {
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    }:
        return "ppt"
    if suffix in {".doc", ".docx"} or guessed_mime in {
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }:
        return "word"
    if suffix in text_ext or guessed_mime.startswith("text/"):
        return "text"
    return "other"


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF using pypdf."""
    try:
        pypdf = importlib.import_module("pypdf")
    except Exception as exc:
        raise HTTPException(500, "Missing dependency: pypdf") from exc
    PdfReader = pypdf.PdfReader

    reader = PdfReader(io.BytesIO(file_bytes))
    texts = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        if txt.strip():
            texts.append(txt.strip())
    return "\n\n".join(texts)


def extract_text_from_ppt(file_bytes: bytes, filename: str | None = None) -> str:
    """Extract text from a PPTX file. Legacy .ppt is not directly supported."""
    suffix = Path(filename or "").suffix.lower()
    if suffix == ".ppt":
        raise HTTPException(
            400, "Legacy .ppt is not directly supported; please convert to .pptx"
        )

    # Try python-pptx first for best compatibility
    try:
        pptx = importlib.import_module("pptx")
        Presentation = pptx.Presentation
        prs = Presentation(io.BytesIO(file_bytes))
        texts = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text:
                    text = shape.text.strip()
                    if text:
                        texts.append(text)
        return "\n".join(texts)
    except Exception:
        # Fallback: parse pptx XML directly (no python-pptx required)
        pass

    try:
        with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
            slide_names = sorted(
                name
                for name in zf.namelist()
                if name.startswith("ppt/slides/slide") and name.endswith(".xml")
            )
            texts = []
            for slide_name in slide_names:
                xml_data = zf.read(slide_name)
                root = ET.fromstring(xml_data)
                # Text nodes in OpenXML are under <a:t>
                for node in root.findall(
                    ".//{http://schemas.openxmlformats.org/drawingml/2006/main}t"
                ):
                    if node.text and node.text.strip():
                        texts.append(node.text.strip())
            return "\n".join(texts)
    except Exception as exc:
        raise HTTPException(500, "Failed to extract text from pptx") from exc


def extract_text_from_word(file_bytes: bytes) -> str:
    """Extract text from a .docx file using python-docx."""
    try:
        docx = importlib.import_module("docx")
        Document = docx.Document
        doc = Document(io.BytesIO(file_bytes))
        texts = [para.text for para in doc.paragraphs if para.text.strip()]
        return "\n".join(texts)
    except Exception as exc:
        raise HTTPException(
            500, f"Failed to extract text from Word document: {exc}"
        ) from exc


def extract_text_from_text_file(file_bytes: bytes) -> str:
    """Decode a text-like file trying several practical encodings."""
    for enc in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return file_bytes.decode(enc)
        except UnicodeDecodeError:
            continue
    # Last-resort fallback: ignore undecodable bytes to keep the pipeline stable
    return file_bytes.decode("utf-8", errors="ignore")


def run_video_ocr(
    video_bytes: bytes,
    filename: str | None,
    frame_step: int,
    max_tokens: int,
) -> dict:
    """Extract every Nth frame from a video, OCR each frame, then merge and deduplicate."""
    if frame_step <= 0:
        raise HTTPException(400, "frame_step must be > 0")

    suffix = Path(filename or "video.mp4").suffix or ".mp4"
    start = time.perf_counter()

    with tempfile.TemporaryDirectory(prefix="video_ocr_") as tmp_dir:
        video_path = Path(tmp_dir) / f"input{suffix}"
        frame_dir = Path(tmp_dir) / "frames"
        frame_dir.mkdir(parents=True, exist_ok=True)

        video_path.write_bytes(video_bytes)
        frame_pattern = str(frame_dir / "frame_%06d.jpg")

        # Use ffmpeg select filter to keep every Nth frame
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-vf",
            f"select='not(mod(n\,{frame_step}))',setpts='N/FRAME_RATE/TB'",
            "-vsync",
            "vfr",
            "-qscale:v",
            "2",
            frame_pattern,
        ]
        try:
            subprocess.run(
                cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        except FileNotFoundError as exc:
            raise HTTPException(500, "ffmpeg not found in PATH") from exc
        except subprocess.CalledProcessError as exc:
            raise HTTPException(500, f"ffmpeg frame extraction failed: {exc}") from exc

        frame_files = sorted(frame_dir.glob("frame_*.jpg"))
        if not frame_files:
            return {
                "frame_step": frame_step,
                "frame_count": 0,
                "extracted_text": "",
                "processing_time": round(time.perf_counter() - start, 3),
            }

        total_frames = len(frame_files)
        print(
            f"[VIDEO-OCR] {filename or 'video'}: {total_frames} frames extracted "
            f"(step={frame_step}), workers={VIDEO_WORKERS}"
        )

        # Parallel OCR with a thread pool
        results: dict[int, str] = {}

        def _ocr_one_frame(idx: int, fpath: Path) -> tuple[int, str]:
            print(f"[VIDEO-OCR] [{idx}/{total_frames}] processing {fpath.name} ...")
            fb = fpath.read_bytes()
            refine = run_ocr_refine(fb, max_tokens=max_tokens)
            print(f"[VIDEO-OCR] [{idx}/{total_frames}] done.")
            return idx, refine["refined_text"]

        with ThreadPoolExecutor(max_workers=VIDEO_WORKERS) as pool:
            futures = {
                pool.submit(_ocr_one_frame, idx, fp): idx
                for idx, fp in enumerate(frame_files, 1)
            }
            for future in as_completed(futures):
                idx, text = future.result()
                results[idx] = text

        # Reassemble in original frame order
        text_blocks = [results[i] for i in sorted(results)]
        merged = _dedupe_text_blocks(text_blocks)

        return {
            "frame_step": frame_step,
            "frame_count": len(frame_files),
            "extracted_text": merged,
            "processing_time": round(time.perf_counter() - start, 3),
        }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.post("/v1/audio/transcriptions")
async def audio_transcriptions(
    file: UploadFile = File(...),
    model: str = Form("Qwen2.5-VL-7B-Instruct"),
    language: Optional[str] = Form(None),
    response_format: Optional[str] = Form("json"),
    authorization: Optional[str] = Header(None),
):
    """Whisper-compatible audio transcription endpoint."""
    verify_api_key(authorization)
    audio_bytes = await file.read()
    ext = file.filename.rsplit(".", 1)[-1] if file.filename else "mp3"

    if model.lower() in ("canary-qwen-2.5b", "canary", "canary-qwen"):
        text = await run_blocking(run_canary_transcribe, audio_bytes, fmt=ext)
    else:
        text = await run_blocking(
            run_audio_transcribe, audio_bytes, ext, language=language
        )

    if response_format == "text":
        from fastapi.responses import PlainTextResponse

        return PlainTextResponse(text)

    return {"text": text}


@app.post("/v1/audio/canary")
async def canary_transcription(
    file: UploadFile = File(...),
    response_format: Optional[str] = Form("json"),
    authorization: Optional[str] = Header(None),
):
    """Dedicated Canary-Qwen-2.5B ASR endpoint — high-accuracy English transcription."""
    verify_api_key(authorization)
    audio_bytes = await file.read()
    ext = file.filename.rsplit(".", 1)[-1] if file.filename else "wav"
    text = await run_blocking(run_canary_transcribe, audio_bytes, fmt=ext)

    if response_format == "text":
        from fastapi.responses import PlainTextResponse

        return PlainTextResponse(text)

    return {"text": text}


@app.post("/v1/ocr", response_model=OCRResult)
async def paddle_ocr_endpoint(
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(None),
):
    """PaddleOCR endpoint returning structured results with bounding boxes and confidence scores."""
    verify_api_key(authorization)
    image_bytes = await file.read()
    structured, full_text = await run_blocking(run_paddle_ocr, image_bytes)
    return OCRResult(
        model="PP-OCRv4-Server",
        results=[OCRBox(**item) for item in structured],
        full_text=full_text,
        text_count=len(structured),
    )


@app.post("/v1/ocr/deepseek", response_model=OCRTextResult)
async def deepseek_ocr_endpoint(
    file: UploadFile = File(...),
    authorization: Optional[str] = Header(None),
):
    """DeepSeek-OCR-2 endpoint returning plain OCR text."""
    verify_api_key(authorization)
    image_bytes = await file.read()
    text = await run_blocking(run_deepseek_ocr2, image_bytes)
    return OCRTextResult(
        model="DeepSeek-OCR-2",
        full_text=text,
        text_count=len([line for line in text.splitlines() if line.strip()]),
    )


@app.post("/v1/ocr/refine", response_model=OCRRefineResult)
async def ocr_refine_endpoint(
    file: UploadFile = File(...),
    max_tokens: int = Form(4096),
    authorization: Optional[str] = Header(None),
):
    """Two-stage OCR: DeepSeek-OCR-2 stage-1 recognition + Qwen2.5-VL stage-2 correction."""
    verify_api_key(authorization)
    image_bytes = await file.read()
    result = await run_blocking(run_ocr_refine, image_bytes, max_tokens)
    return OCRRefineResult(
        stage1_text=result["stage1_text"],
        paddle_raw=[OCRBox(**item) for item in result["paddle_raw"]],
        paddle_text=result["paddle_text"],
        refined_text=result["refined_text"],
        text_count=result["text_count"],
        stage1_time=result["stage1_time"],
        stage2_time=result["stage2_time"],
    )


@app.post("/v1/ocr/paddle-refine", response_model=OCRRefineResult)
async def paddle_refine_endpoint(
    file: UploadFile = File(...),
    max_tokens: int = Form(4096),
    authorization: Optional[str] = Header(None),
):
    """Two-stage OCR: PaddleOCR stage-1 recognition + Qwen2.5-VL stage-2 correction."""
    verify_api_key(authorization)
    image_bytes = await file.read()
    result = await run_blocking(run_paddle_ocr_refine, image_bytes, max_tokens)
    return OCRRefineResult(
        model="PP-OCRv4-Server+Qwen2.5-VL",
        stage1_model="PP-OCRv4-Server",
        stage1_text=result["stage1_text"],
        paddle_raw=[OCRBox(**item) for item in result["paddle_raw"]],
        paddle_text=result["paddle_text"],
        refined_text=result["refined_text"],
        text_count=result["text_count"],
        stage1_time=result["stage1_time"],
        stage2_time=result["stage2_time"],
    )


@app.post("/v1/video/ocr", response_model=VideoOCRResult)
async def video_ocr_endpoint(
    file: UploadFile = File(...),
    frame_step: int = Form(VIDEO_FRAME_STEP),
    max_tokens: int = Form(4096),
    authorization: Optional[str] = Header(None),
):
    """Video OCR: extract every Nth frame, OCR each, then merge and deduplicate text."""
    verify_api_key(authorization)
    video_bytes = await file.read()
    result = await run_blocking(
        run_video_ocr,
        video_bytes=video_bytes,
        filename=file.filename,
        frame_step=frame_step,
        max_tokens=max_tokens,
    )
    return VideoOCRResult(
        frame_step=result["frame_step"],
        frame_count=result["frame_count"],
        extracted_text=result["extracted_text"],
        processing_time=result["processing_time"],
    )


@app.post("/v1/extract/file", response_model=UnifiedExtractResult)
async def extract_file_endpoint(
    file: UploadFile = File(...),
    language: Optional[str] = Form(None),
    frame_step: int = Form(VIDEO_FRAME_STEP),
    max_tokens: int = Form(4096),
    authorization: Optional[str] = Header(None),
):
    """Unified extraction endpoint supporting image/audio/video/pdf/ppt/word/text files."""
    verify_api_key(authorization)
    t0 = time.perf_counter()
    file_bytes = await file.read()
    file_type = detect_file_type(file.filename, file.content_type)

    if file_type == "image":
        # Default image extraction uses the two-stage refine OCR pipeline
        result = await run_blocking(run_ocr_refine, file_bytes, max_tokens=max_tokens)
        extracted_text = result["refined_text"]
    elif file_type == "audio":
        ext = Path(file.filename or "audio.mp3").suffix.lstrip(".") or "mp3"
        extracted_text = await run_blocking(
            run_audio_transcribe, file_bytes, fmt=ext, language=language
        )
    elif file_type == "video":
        result = await run_blocking(
            run_video_ocr,
            video_bytes=file_bytes,
            filename=file.filename,
            frame_step=frame_step,
            max_tokens=max_tokens,
        )
        extracted_text = result["extracted_text"]
    elif file_type == "pdf":
        extracted_text = await run_blocking(extract_text_from_pdf, file_bytes)
    elif file_type == "ppt":
        extracted_text = await run_blocking(
            extract_text_from_ppt, file_bytes, filename=file.filename
        )
    elif file_type == "word":
        extracted_text = await run_blocking(extract_text_from_word, file_bytes)
    elif file_type in {"text", "other"}:
        extracted_text = await run_blocking(extract_text_from_text_file, file_bytes)
    else:
        raise HTTPException(400, f"Unsupported file type: {file_type}")

    return UnifiedExtractResult(
        file_type=file_type,
        extracted_text=extracted_text,
        processing_time=round(time.perf_counter() - t0, 3),
    )


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------
@app.get("/health")
async def health():
    return {
        "status": "ok",
        "vision_model": VISION_MODEL_PATH,
        "deepseek_ocr2_model": DEEPSEEK_OCR2_MODEL_PATH,
        "whisper_model": WHISPER_MODEL_SIZE,
        "canary_model": CANARY_MODEL_PATH,
        "paddle_ocr": "PP-OCRv4-Server",
        "paddle_ocr_gpu": PADDLE_OCR_GPU_ID,
    }


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("server:app", host=HOST, port=PORT, workers=1)
