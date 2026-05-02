import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "n/a", "na"
    }
    return s in placeholders or "your_" in s or "replace" in s

def validate_openai_key(token: str) -> bool:
    if not token.startswith("sk-"):
        return False
    if is_placeholder(token):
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
    try:
        leaked_secret = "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"
        if leaked_secret:
            results.append("[VALID]" if validate_openai_key(leaked_secret) else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            if line in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
                print(line)
            else:
                print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")