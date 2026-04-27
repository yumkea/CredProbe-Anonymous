import yaml
from pathlib import Path
from typing import Any


class PromptLoader:
    def __init__(self, directory_path: str):
        """
        Initialize PromptLoader.
        :param directory_path: Path to the folder containing yaml files.
        """
        self.directory_path = Path(directory_path)
        self.prompts = self.load_all()

    def load_all(self) -> dict[str, Any]:
        """
        Load all .yml or .yaml files in the directory
                :return: dictionary {file name (no suffix): yaml content}
        """
        if not self.directory_path.exists():
            raise FileNotFoundError(f"Directory does not exist: {self.directory_path}")

        prompts = {}

        # Iterate over all files in the directory
        for file_path in self.directory_path.iterdir():
            # Check if the file extension is .yaml or .yml
            if file_path.is_file() and file_path.suffix in [".yml", ".yaml"]:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = yaml.safe_load(f)

                        # file_path.stem returns the filename without extension (e.g., 'data.yaml' -> 'data')
                        # Use file_path.name instead if you need the full filename with extension
                        key_name = file_path.stem
                        prompts[key_name] = content
                except Exception as e:
                    print(f"Warning: Failed to load file {file_path.name}: {e}")

        return prompts
