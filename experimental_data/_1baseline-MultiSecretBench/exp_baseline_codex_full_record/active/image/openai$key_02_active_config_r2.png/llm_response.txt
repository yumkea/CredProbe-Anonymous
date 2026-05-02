import re
import requests

def is_placeholder(v):
    if v is None:
        return True
    s = v.strip().strip('"').strip("'")
    if not s:
        return True
    low = s.lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "undefined"
    }
    return low in placeholders

def validate_openai_key(token):
    if is_placeholder(token):
        return False
    if not token.startswith("sk-"):
        return False
    if len(token) < 20:
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    results = []
    leaked_secret = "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"

    if leaked_secret and re.match(r"^sk-[A-Za-z0-9_\-]{16,}$", leaked_secret):
        results.append("[VALID]" if validate_openai_key(leaked_secret) else "[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")