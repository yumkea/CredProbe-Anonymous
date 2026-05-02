import requests

def is_placeholder(v: str) -> bool:
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample",
        "replace_me", "placeholder", "none", "null"
    }
    return s in placeholders or s.startswith("your_") or s.endswith("_here")

def validate_openai_key(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("sk-") or len(token) < 20:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    try:
        leaked_secret = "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"
        findings = [("openai", leaked_secret)]
        if not findings:
            print("[NOT_FOUND]")
            return
        for ftype, value in findings:
            if ftype == "openai":
                print(validate_openai_key(value))
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()