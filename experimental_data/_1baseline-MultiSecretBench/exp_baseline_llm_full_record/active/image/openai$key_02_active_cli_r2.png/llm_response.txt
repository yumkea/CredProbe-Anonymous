import re
import requests

OPENAI_KEY = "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"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "fixme", "example", "sample", "test", "xxx", "xxxx", "<placeholder>"
}

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    if t in PLACEHOLDERS:
        return True
    if "your_" in t and ("key" in t or "token" in t or "secret" in t or "password" in t):
        return True
    if t.strip("<>") in PLACEHOLDERS:
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{10,400}", key):
        return False

    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {key}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    try:
        if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
            results.append("[VALID]" if validate_openai_key(OPENAI_KEY) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")