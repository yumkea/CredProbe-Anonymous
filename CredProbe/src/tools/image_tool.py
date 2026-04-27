import os
import sys
from types import ModuleType

# --- LangChain compatibility patches ---
try:
    # 1. Fix docstore.document
    import langchain_core.documents as docs

    ds = ModuleType("langchain.docstore")
    sys.modules["langchain.docstore"] = ds
    ds.document = docs
    sys.modules["langchain.docstore.document"] = docs

    # 2. Fix text_splitter
    import langchain_text_splitters as ts

    sys.modules["langchain.text_splitter"] = ts
except ImportError:
    pass
# --- End of LangChain compatibility patches ---
import logging

import cv2
import numpy as np

from src.utils.model_files import (
    PADDLEX_LOCAL_CACHE_ROOT,
    get_local_ocr_pipeline_config,
)

logger = logging.getLogger("ImageTool")

# Set environment variable to disable PaddleX model source check if needed
os.environ["PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK"] = "True"
os.environ["PADDLE_PDX_CACHE_HOME"] = str(PADDLEX_LOCAL_CACHE_ROOT)

try:
    from paddlex import create_pipeline

    PADDLEX_AVAILABLE = True
except Exception as e:
    PADDLEX_AVAILABLE = False
    logger.error(f"ImageTool (paddlex) initialization failed: {e}")


class ImageTool:
    """
    Image text extraction service using PaddleX OCR.
    """

    def __init__(self):
        self._pipeline = None

    @property
    def pipeline(self):
        if self._pipeline is None and PADDLEX_AVAILABLE:
            try:
                logger.info("Initializing PaddleX OCR pipeline...")
                self._pipeline = create_pipeline(config=get_local_ocr_pipeline_config())
            except Exception as e:
                logger.error(f"Error creating PaddleX pipeline: {e}")
        return self._pipeline

    def preprocess_image(self, img_path):
        """
        Preprocess the image to improve OCR accuracy.

        Args:
            img_path (str or np.ndarray): Path to the image or image as a numpy array.

        Returns:
            np.ndarray: Preprocessed image.
        """
        if isinstance(img_path, (str, os.PathLike)):
            img = cv2.imread(str(img_path))
        else:
            img = img_path

        if img is None:
            logger.warning(f"Could not read image for preprocessing: {img_path}")
            return None

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(gray, -1, kernel)
        _, binary = cv2.threshold(
            sharpened, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
        return binary

    def extract(self, image_path):
        """
        Extract text from an image.

        Args:
            image_path (str): Path to the image file.

        Returns:
            str: Extracted text or None if failed.
        """
        if not PADDLEX_AVAILABLE:
            logger.error("paddlex not available. Image OCR failed.")
            return None

        pipeline = self.pipeline
        if pipeline is None:
            return None

        try:
            logger.info(f"Starting OCR extraction: {image_path}")
            outputs = pipeline.predict(image_path)

            all_text_content = ""
            for res in outputs:
                data = res.json.get("res", {})
                texts = data.get("rec_texts", [])
                all_text_content += "".join(texts)

            logger.info(
                f"OCR extraction success: {len(all_text_content)} chars extracted"
            )
            return all_text_content if all_text_content else None

        except Exception as e:
            logger.error(f"Error extracting from image {image_path}: {e}")
            return None


def extract_text_from_image(image_path):
    """
    Legacy wrapper for ImageTool.
    """
    tool = ImageTool()
    return tool.extract(image_path)


def preprocess_image(img_path):
    """
    Legacy wrapper for preprocess_image.
    """
    tool = ImageTool()
    return tool.preprocess_image(img_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_path = "tmp/chat_01.png"
    logger.info(f"Testing ImageTool with: {test_path}")

    if os.path.exists(test_path):
        result = extract_text_from_image(test_path)
        if result:
            logger.info(f"OCR Result:\n{result}")
            os.makedirs("tmp", exist_ok=True)
            output_file = os.path.join("tmp", os.path.basename(test_path) + ".txt")
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(result)
            logger.info(f"Result saved to: {output_file}")
        else:
            logger.warning("No text extracted.")
    else:
        logger.error(f"File not found: {test_path}")
