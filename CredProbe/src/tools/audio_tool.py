import logging
import os

from src.utils.model_files import WHISPER_LOCAL_DIR, ensure_whisper_cache_copied

logger = logging.getLogger("AudioTool")

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False


class AudioTool:
    """
    Audio text extraction service using OpenAI's Whisper model.
    """
    
    def __init__(self, model_size="base"):
        self.model_size = model_size
        self._model = None
        
    @property
    def model(self):
        if self._model is None and WHISPER_AVAILABLE:
            try:
                logger.info(f"Loading Whisper model: {self.model_size}")
                ensure_whisper_cache_copied()
                self._model = whisper.load_model(
                    self.model_size,
                    download_root=str(WHISPER_LOCAL_DIR),
                )
            except Exception as e:
                logger.error(f"Error loading Whisper model: {e}")
        return self._model

    def extract(self, audio_path):
        """
        Extract text from an audio file via transcription.
        
        Args:
            audio_path (str): Path to the audio file.
            
        Returns:
            str: Transcribed text or None if failed.
        """
        if not WHISPER_AVAILABLE:
            logger.error("Whisper module not available.")
            return None
            
        model = self.model
        if model is None:
            return None
            
        try:
            logger.info(f"Starting audio transcription: {audio_path}")
            result = model.transcribe(audio_path)
            text = result.get("text", "")
            logger.info(f"Audio extraction success: {len(text)} chars extracted")
            return text
                
        except Exception as e:
            if "No such file" in str(e):
                logger.error(f"Audio file not found: {audio_path}")
            else:
                logger.error(f"Error extracting from audio {os.path.basename(audio_path)}: {e}")
            return None


def extract_text_from_audio(audio_path, model_size="base"):
    """
    Legacy wrapper for AudioTool.
    """
    tool = AudioTool(model_size)
    return tool.extract(audio_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    test_path = "tmp/audio_001.mp3"
    logger.info(f"Testing AudioTool with: {test_path}")
    
    if os.path.exists(test_path):
        result = extract_text_from_audio(test_path)
        if result:
            logger.info(f"Extraction Result:\n{result}")
            os.makedirs("tmp", exist_ok=True)
            output_file = os.path.join("tmp", os.path.basename(test_path) + ".txt")
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(result)
            logger.info(f"Result saved to: {output_file}")
        else:
            logger.warning("No text extracted.")
    else:
        logger.error(f"File not found: {test_path}")
