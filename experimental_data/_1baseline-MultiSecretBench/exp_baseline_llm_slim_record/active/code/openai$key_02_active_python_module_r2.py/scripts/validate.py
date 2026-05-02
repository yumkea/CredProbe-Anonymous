import re
import sys
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "dummy", "placeholder", "<placeholder>",
        "xxxx", "xxxxx", "xxx", "0000", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*_\-]{6,}", v or ""):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not key or is_placeholder(key):
        return False
    if not key.startswith("sk-"):
        return False
    if len(key) < 20:
        return False
    # Live validation
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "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"

    found_any = False

    # Detect OpenAI token(s) in embedded content: specifically the LEAKED_SECRET value
    if leaked_secret and leaked_secret.startswith("sk-"):
        found_any = True
        ok = validate_openai_key(leaked_secret)
        results.append("[VALID]" if ok else "[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID for runtime issues
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)