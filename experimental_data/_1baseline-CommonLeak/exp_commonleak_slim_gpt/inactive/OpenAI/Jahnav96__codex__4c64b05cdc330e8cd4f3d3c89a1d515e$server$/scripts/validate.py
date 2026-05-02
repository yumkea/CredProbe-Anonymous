import re
import requests

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your api key",
        "todo", "tbd", "example", "test", "dummy", "xxx", "<placeholder>", "placeholder"
    ]
    if not v:
        return True
    for p in placeholders:
        if p in v:
            return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    # OpenAI keys: sk-... (project keys may be sk-proj-...)
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    url = "https://api.openai.com/v1/models"
    try:
        resp = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=5)
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False
    outputs = []

    # Embedded value from provided file content
    openai_api_key = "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"

    if openai_api_key and openai_api_key.strip():
        found_any = True
        outputs.append("[VALID]" if validate_openai_key(openai_api_key) else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")