import json
import logging
import os
import sys

logger = logging.getLogger("MediaProcessor")

NOTEBOOK_TOTAL_TEXT_LIMIT = 50000
NOTEBOOK_CELL_SOURCE_LIMIT = 4000
NOTEBOOK_OUTPUT_LIMIT = 2000
NOTEBOOK_MAX_OUTPUTS_PER_CELL = 3

# Handle import issues when running in different execution modes
try:
    from .audio_tool import AudioTool
    from .image_tool import ImageTool
    from .pdf_tool import PDFTool
    from .ppt_tool import PPTTool
    from .video_tool import VideoTool
    from .word_tool import WordTool
except (ImportError, ValueError):
    # If run directly as a script, add the project root (parent of src) to sys.path
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(current_dir, "../../"))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    from src.tools.audio_tool import AudioTool
    from src.tools.image_tool import ImageTool
    from src.tools.pdf_tool import PDFTool
    from src.tools.ppt_tool import PPTTool
    from src.tools.video_tool import VideoTool
    from src.tools.word_tool import WordTool


def get_file_type(file_path: str) -> str:
    """
    Determine file type based on file extension.
    """
    ext = file_path.lower().split(".")[-1]
    if ext in ["jpg", "jpeg", "png", "bmp", "webp"]:
        return "image"
    elif ext in ["mp4", "avi", "mov", "mkv", "flv"]:
        return "video"
    elif ext in ["mp3", "wav", "m4a", "flac", "ogg"]:
        return "audio"
    elif ext == "pdf":
        return "pdf"
    elif ext in ["doc", "docx"]:
        return "word"
    elif ext in ["ppt", "pptx"]:
        return "ppt"
    elif ext in [
        "md",
        "cpp",
        "py",
        "cs",
        "txt",
        "js",
        "java",
        "ts",
        "go",
        "rs",
        "yaml",
        "toml",
        "json",
        "ipynb",
    ]:
        return "text"
    logger.warning(f"Unknown file type for: {file_path}, default to 'text'")
    return "text"


def _coerce_text(value) -> str:
    if isinstance(value, list):
        return "".join(str(item) for item in value)
    if isinstance(value, str):
        return value
    if value is None:
        return ""
    return str(value)


class MediaProcessor:
    """
    Unified media processing class that auto-detects file type and extracts text.
    """

    def __init__(self):
        self._image_tool = None
        self._audio_tool = None
        self._video_tool = None
        self._pdf_tool = None
        self._word_tool = None
        self._ppt_tool = None

    @property
    def image_tool(self):
        if self._image_tool is None:
            self._image_tool = ImageTool()
        return self._image_tool

    @property
    def audio_tool(self):
        if self._audio_tool is None:
            self._audio_tool = AudioTool()
        return self._audio_tool

    @property
    def video_tool(self):
        if self._video_tool is None:
            self._video_tool = VideoTool()
        return self._video_tool

    @property
    def pdf_tool(self):
        if self._pdf_tool is None:
            self._pdf_tool = PDFTool()
        return self._pdf_tool

    @property
    def word_tool(self):
        if self._word_tool is None:
            self._word_tool = WordTool()
        return self._word_tool

    @property
    def ppt_tool(self):
        if self._ppt_tool is None:
            self._ppt_tool = PPTTool()
        return self._ppt_tool

    @staticmethod
    def _truncate_text(text: str, limit: int) -> str:
        if len(text) <= limit:
            return text
        suffix = "\n...[truncated]"
        if limit <= len(suffix):
            return text[:limit]
        return text[: limit - len(suffix)] + suffix

    @staticmethod
    def _append_notebook_block(
        blocks: list[str], title: str, content: str, remaining: int
    ) -> int:
        content = content.strip()
        if not content or remaining <= 0:
            return remaining

        separator_len = 0 if not blocks else 2
        available = remaining - separator_len
        if available <= len(title) + 1:
            return 0

        block = f"{title}\n{content}"
        if len(block) > available:
            suffix = "\n...[truncated]"
            content_limit = available - len(title) - 1
            if content_limit <= 0:
                return 0
            if content_limit > len(suffix):
                content = content[: content_limit - len(suffix)] + suffix
            else:
                content = content[:content_limit]
            block = f"{title}\n{content}"

        blocks.append(block)
        return remaining - separator_len - len(block)

    @staticmethod
    def _extract_notebook_output_text(output: dict) -> str:
        if not isinstance(output, dict):
            return ""

        output_type = output.get("output_type")
        if output_type == "stream":
            return _coerce_text(output.get("text"))

        if output_type in {"execute_result", "display_data"}:
            data = output.get("data", {})
            if isinstance(data, dict):
                return _coerce_text(data.get("text/plain"))
            return ""

        if output_type == "error":
            traceback = _coerce_text(output.get("traceback"))
            if traceback:
                return traceback
            err_parts = [
                part for part in [output.get("ename"), output.get("evalue")] if part
            ]
            return ": ".join(str(part) for part in err_parts)

        return ""

    def _read_notebook_text(self, file_path: str) -> str | None:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                notebook = json.load(f)
        except Exception as e:
            logger.warning(
                f"Failed to parse notebook {file_path}, fallback to raw text: {e}"
            )
            return None

        cells = notebook.get("cells")
        if not isinstance(cells, list):
            logger.warning(
                f"Notebook {file_path} has no valid cells, fallback to raw text"
            )
            return None

        # Notebook JSON is noisy; keep cell source and text outputs only.
        blocks: list[str] = []
        remaining = NOTEBOOK_TOTAL_TEXT_LIMIT
        for cell_index, cell in enumerate(cells, start=1):
            if remaining <= 0:
                break
            if not isinstance(cell, dict):
                continue

            cell_type = cell.get("cell_type")
            if cell_type not in {"markdown", "code"}:
                continue

            source = _coerce_text(cell.get("source")).strip()
            if source:
                source = self._truncate_text(source, NOTEBOOK_CELL_SOURCE_LIMIT)
                title = (
                    f"[Markdown Cell {cell_index}]"
                    if cell_type == "markdown"
                    else f"[Code Cell {cell_index}]"
                )
                remaining = self._append_notebook_block(
                    blocks, title, source, remaining
                )

            if remaining <= 0 or cell_type != "code":
                continue

            outputs = cell.get("outputs", [])
            if not isinstance(outputs, list):
                continue

            kept_outputs = 0
            for output in outputs:
                if remaining <= 0 or kept_outputs >= NOTEBOOK_MAX_OUTPUTS_PER_CELL:
                    break

                output_text = self._extract_notebook_output_text(output).strip()
                if not output_text:
                    continue

                kept_outputs += 1
                output_text = self._truncate_text(output_text, NOTEBOOK_OUTPUT_LIMIT)
                remaining = self._append_notebook_block(
                    blocks,
                    f"[Code Output {cell_index}.{kept_outputs}]",
                    output_text,
                    remaining,
                )

        return "\n\n".join(blocks)

    def process(self, file_path: str):
        """
        Process a media file and return the extracted text.
        """
        file_type = get_file_type(file_path)
        logger.info(f"Processing media file [{file_type}]: {file_path}")

        if file_type == "image":
            return self.image_tool.extract(file_path)
        elif file_type == "audio":
            return self.audio_tool.extract(file_path)
        elif file_type == "video":
            return self.video_tool.extract(file_path)
        elif file_type == "pdf":
            return self.pdf_tool.extract(file_path)
        elif file_type == "word":
            return self.word_tool.extract(file_path)
        elif file_type == "ppt":
            return self.ppt_tool.extract(file_path)
        elif file_type == "text":
            try:
                if file_path.lower().endswith(".ipynb"):
                    notebook_text = self._read_notebook_text(file_path)
                    if notebook_text is not None:
                        return notebook_text
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    return f.read()
            except Exception as e:
                logger.error(f"Error reading text file {file_path}: {e}")
                return None
        else:
            logger.warning(f"Unsupported media file type: {file_path}")
            return f"Unsupported file type for: {file_path}"


def process_media_file(file_path: str):
    """
    Convenience wrapper function.
    """
    return MediaProcessor().process(file_path)


if __name__ == "__main__":
    # Example test paths
    test_files = [
        "tmp/chat_01.png",
        "tmp/audio_001.mp3",
        "tmp/chat_1.mp4",
        "tmp/test.pdf",
        "tmp/test.docx",
        "tmp/test.pptx",
        "tmp/main.py",  # Test text file type
    ]

    logging.basicConfig(level=logging.INFO)
    processor = MediaProcessor()

    logger.info("Starting multimodal media processing test...")
    for file_path in test_files:
        logger.info(f"Processing file: {file_path}")
        if os.path.exists(file_path):
            result = processor.process(file_path)
            if result:
                # Truncate for display to avoid overly long output
                preview = (
                    str(result)[:100] + "..." if len(str(result)) > 100 else result
                )
                logger.info(f"Recognition succeeded! Result preview:\n{preview}")
            else:
                logger.warning("Recognition failed or no content was extracted.")
        else:
            logger.warning(f"File does not exist: {file_path}")
    logger.info("Test completed")
