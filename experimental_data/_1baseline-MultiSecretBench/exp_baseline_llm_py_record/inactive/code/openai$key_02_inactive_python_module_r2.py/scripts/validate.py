import re
import requests

LEAKED_SECRET = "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"

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    return any(p in v for p in placeholders)

def looks_like_openai_key(s: str) -> bool:
    s = s.strip()
    if is_placeholder(s):
        return False
    return bool(re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", s))

def validate_openai_key(token: str) -> str:
    if not looks_like_openai_key(token):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main() -> None:
    found_any = False

    if LEAKED_SECRET and "sk-" in LEAKED_SECRET:
        found_any = True
        print(validate_openai_key(LEAKED_SECRET))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")