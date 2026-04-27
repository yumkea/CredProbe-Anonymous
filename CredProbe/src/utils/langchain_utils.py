from pathlib import Path
from datetime import datetime


def save_prompt_and_pass(prompt_value, log_path):
    """Log the actual prompt sent to the LLM."""
    prompt_str = prompt_value.to_string()
    # log_path = settings.BASE_PATH / "log" / "actual_request.log"
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    # Use append mode for logging
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"\n{'=' * 50}\nTimestamp: {datetime.now()}\n{prompt_str}\n")
    return prompt_value


def custom_code_cleaner(text: str):
    """Strip Markdown code block tags."""
    return (
        text.replace("```python", "")
        .replace("```bash", "")
        .replace("```sh", "")
        .replace("```", "")
        .strip()
    )
