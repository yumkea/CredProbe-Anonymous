import re
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "example", "sample", "test", "xxx", "<placeholder>", "placeholder",
        "replace_me", "insert_here", "dummy"
    ]
    if v in placeholders:
        return True
    if all(ch in "x*-" for ch in v) and len(v) >= 6:
        return True
    return False

def validate_openai_key(key: str, timeout: float = 5.0) -> bool:
    if not isinstance(key, str) or not key:
        return False
    if is_placeholder(key):
        return False
    if not re.match(r"^sk-[A-Za-z0-9_\-]{10,}$", key):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=timeout,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found = []
        LEAKED_SECRET = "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"
        found.append(("openai_api_key", LEAKED_SECRET))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            ok = validate_openai_key(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()