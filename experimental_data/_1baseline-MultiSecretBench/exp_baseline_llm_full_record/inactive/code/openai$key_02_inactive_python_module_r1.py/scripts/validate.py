import requests
import re

OPENAI_KEY = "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"

def is_placeholder(s: str) -> bool:
    x = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxx", "xxxxx",
        "redacted", "null", "none"
    ]
    if x in placeholders:
        return True
    if re.fullmatch(r"x{3,}", x):
        return True
    return False

def validate_openai_key_live(key: str) -> bool:
    if not isinstance(key, str) or not key:
        return False
    if is_placeholder(key):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found_any = False

        # Only one secret present in provided text: OpenAI API key
        if OPENAI_KEY and isinstance(OPENAI_KEY, str):
            found_any = True
            ok = validate_openai_key_live(OPENAI_KEY)
            print("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID on any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()