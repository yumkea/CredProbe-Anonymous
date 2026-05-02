import re
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().lower().strip('"').strip("'")
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "apikey", "api_key"
    }
    return s in placeholders or s == ""

def validate_openai_key(token):
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"sk-[A-Za-z0-9_\-]{20,}", token):
        return False
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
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
        leaked_secret = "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"
        found = []

        if leaked_secret and leaked_secret.strip():
            found.append(("openai", leaked_secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "openai":
                print("[VALID]" if validate_openai_key(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()