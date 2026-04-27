# OCR API Reference

## 1. DeepSeek-OCR-2 Plain OCR

### `POST /v1/ocr/deepseek`

Single-stage OCR using DeepSeek-OCR-2. Returns plain text without post-correction.

**Request:** `multipart/form-data`

| Field | Description |
|-------|-------------|
| `file` | Image file |

**Response:**
```json
{
  "model": "DeepSeek-OCR-2",
  "full_text": "...",
  "text_count": 12
}
```

---

## 2. PaddleOCR Structured OCR

### `POST /v1/ocr`

Structured OCR using PP-OCRv4-Server. Returns bounding boxes, confidence scores, and full text.

**Request:** `multipart/form-data`

| Field | Description |
|-------|-------------|
| `file` | Image file |

**Response:**
```json
{
  "model": "PP-OCRv4-Server",
  "results": [{"text": "...", "confidence": 0.99, "bbox": [[0,0],[1,0],[1,1],[0,1]]}],
  "full_text": "...",
  "text_count": 10
}
```

---

## 3. Two-Stage Refine OCR

### `POST /v1/ocr/refine`

Two-stage OCR: DeepSeek-OCR-2 stage-1 recognition + Qwen2.5-VL stage-2 correction.
PaddleOCR structured results are included as a reference.

**Request:** `multipart/form-data`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `file` | file | — | Image file |
| `max_tokens` | int | 4096 | Max tokens for the Qwen correction stage |

**Response:**
```json
{
  "model": "DeepSeek-OCR-2+Qwen2.5-VL",
  "stage1_model": "DeepSeek-OCR-2",
  "stage1_text": "...",
  "paddle_raw": [{"text": "...", "confidence": 0.99, "bbox": [[0,0],[1,0],[1,1],[0,1]]}],
  "paddle_text": "...",
  "refined_text": "...",
  "text_count": 10,
  "stage1_time": 0.4,
  "stage2_time": 2.1
}
```

### `POST /v1/ocr/paddle-refine`

Two-stage OCR: PaddleOCR stage-1 recognition + Qwen2.5-VL stage-2 correction.

**Request:** same as `/v1/ocr/refine`

**Response:** same schema; `model` is `"PP-OCRv4-Server+Qwen2.5-VL"`, `stage1_model` is `"PP-OCRv4-Server"`.

---

## 4. Video OCR

### `POST /v1/video/ocr`

Extracts every Nth frame from a video, runs refine OCR on each frame, then merges and deduplicates the text.

**Request:** `multipart/form-data`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `file` | file | — | Video file |
| `frame_step` | int | 20 | Extract one frame every N frames |
| `max_tokens` | int | 4096 | Max tokens for per-frame OCR |

**Response:**
```json
{
  "model": "DeepSeek-OCR-2+Qwen2.5-VL",
  "frame_step": 20,
  "frame_count": 37,
  "extracted_text": "...",
  "processing_time": 28.4
}
```

---

## 5. Unified File Extraction

### `POST /v1/extract/file`

Automatically detects the file type and routes to the appropriate extraction pipeline.

**Supported types:**

| Type | Pipeline |
|------|----------|
| `image` | DeepSeek-OCR-2 + Qwen2.5-VL refine OCR |
| `audio` | Whisper transcription |
| `video` | Frame OCR + deduplication |
| `pdf` | Readable text layer extraction |
| `ppt` / `pptx` | Slide text extraction |
| `word` | Paragraph text extraction |
| `text` / `other` | Encoding-aware text decoding |

**Request:** `multipart/form-data`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `file` | file | — | Input file |
| `language` | string | — | Audio language hint (e.g. `"en"`, `"zh"`) |
| `frame_step` | int | 20 | Video frame extraction interval |
| `max_tokens` | int | 4096 | Image OCR max tokens |

**Response:**
```json
{
  "file_type": "image",
  "extracted_text": "...",
  "processing_time": 1.83
}
```

---

## 6. Audio Transcription

### `POST /v1/audio/transcriptions`

Whisper-compatible transcription endpoint. Supports Canary-Qwen-2.5B when `model` is set to `canary-qwen-2.5b`.

**Request:** `multipart/form-data`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `file` | file | — | Audio file |
| `model` | string | `Qwen2.5-VL-7B-Instruct` | Model name; use `canary-qwen-2.5b` for Canary |
| `language` | string | — | Language hint (Whisper only) |
| `response_format` | string | `json` | `json` or `text` |

**Response (`json`):**
```json
{"text": "..."}
```

### `POST /v1/audio/canary`

Dedicated Canary-Qwen-2.5B ASR endpoint — high-accuracy English transcription with punctuation and casing.

**Request:** `multipart/form-data`

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `file` | file | — | Audio file (`.wav` / `.flac` / `.mp3`, etc.) |
| `response_format` | string | `json` | `json` or `text` |

**Response (`json`):**
```json
{"text": "Transcribed text with punctuation and capitalization."}
```

> **Note:** Canary-Qwen-2.5B supports English only. Recommended input: ≤ 40 s, 16 kHz sample rate.

---

## 7. Authentication

All endpoints (except `/health`) support Bearer token authentication:

```http
Authorization: Bearer <OCR_API_KEY>
```

The API key is configured via the `OCR_API_KEY` environment variable or `server_config.toml`.

---

## 8. Health Check

### `GET /health`

Returns service status and loaded model information.

**Response:**
```json
{
  "status": "ok",
  "vision_model": "./Qwen2.5-VL-7B-Instruct",
  "deepseek_ocr2_model": "./DeepSeek-OCR-2-model",
  "whisper_model": "large-v3",
  "canary_model": "./canary-qwen-2.5b",
  "paddle_ocr": "PP-OCRv4-Server",
  "paddle_ocr_gpu": 5
}
```
