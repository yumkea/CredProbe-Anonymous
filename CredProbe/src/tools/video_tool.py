import logging
import os
import sys
import tempfile
from pathlib import Path
from types import ModuleType

import cv2

from src.utils.model_files import (
    PADDLEX_LOCAL_CACHE_ROOT,
    get_local_ocr_pipeline_config,
)

logger = logging.getLogger("VideoTool")
os.environ["PADDLE_PDX_CACHE_HOME"] = str(PADDLEX_LOCAL_CACHE_ROOT)


# --- LangChain compatibility patches ---
def apply_patches():
    try:
        import langchain_core.documents as docs

        ds = ModuleType("langchain.docstore")
        sys.modules["langchain.docstore"] = ds
        ds.document = docs
        sys.modules["langchain.docstore.document"] = docs

        import langchain_text_splitters as ts

        sys.modules["langchain.text_splitter"] = ts
    except ImportError:
        pass


apply_patches()

try:
    from paddlex import create_pipeline

    PADDLEX_AVAILABLE = True
except Exception as e:
    PADDLEX_AVAILABLE = False
    logger.error(f"VideoTool (paddlex) initialization failed: {e}")


class VideoTool:
    """
    Video text extraction service using PaddleX OCR.
    """

    def __init__(self):
        self._pipeline = None

    @property
    def pipeline(self):
        if self._pipeline is None and PADDLEX_AVAILABLE:
            try:
                logger.info("Initializing PaddleX OCR pipeline for video...")
                self._pipeline = create_pipeline(config=get_local_ocr_pipeline_config())
            except Exception as e:
                logger.error(f"Error creating PaddleX pipeline: {e}")
        return self._pipeline

    def extract(self, video_path, frame_interval=30, similarity_threshold=0.9):
        """
        Optimized video text extraction.
        1. Avoid creating pipeline inside the loop.
        2. Add simple deduplication to reduce redundancy.
        3. Optimize frame-seeking performance.
        """
        pipeline = self.pipeline
        if not pipeline:
            logger.error("paddlex not available. Video extraction failed.")
            return "Error: paddlex not available."

        logger.info(
            f"Starting video text extraction: {video_path} (interval: {frame_interval})"
        )
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            logger.error(f"Could not open video: {video_path}")
            return None

        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        all_texts = []
        last_text = ""

        # Use efficient frame-seeking
        for frame_idx in range(0, total_frames, frame_interval):
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if not ret:
                break

            # Process directly in memory (if paddlex supports ndarray) or write to a temp file quickly
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
                temp_path = tmp.name
                cv2.imwrite(temp_path, frame)

            try:
                outputs = pipeline.predict(temp_path)
                current_text = ""
                for res in outputs:
                    texts = res.json.get("res", {}).get("rec_texts", [])
                    current_text += "".join(texts)

                # Simple dedup: skip frame if content is nearly identical to the previous sample
                if current_text.strip() and current_text != last_text:
                    all_texts.append(f"[{frame_idx}] {current_text}")
                    last_text = current_text
            finally:
                if os.path.exists(temp_path):
                    os.remove(temp_path)

        cap.release()
        result_text = "\n".join(all_texts) if all_texts else None
        logger.info(
            f"Video extraction success: {len(all_texts)} frames with text found"
        )
        return result_text


def extract_text_from_video(video_path, frame_interval=30):
    """
    Legacy wrapper for VideoTool.
    """
    tool = VideoTool()
    return tool.extract(video_path, frame_interval=frame_interval)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_path = "tmp/chat_1.mp4"
    if os.path.exists(test_path):
        tool = VideoTool()
        logger.info(f"Processing video: {test_path}...")
        result = tool.extract(test_path)
        if result:
            output_file = Path("tmp") / f"{Path(test_path).stem}.txt"
            output_file.write_text(result, encoding="utf-8")
            logger.info(f"Saved to {output_file}")
        else:
            logger.warning("No text extracted.")
    else:
        logger.error(f"File not found: {test_path}")
