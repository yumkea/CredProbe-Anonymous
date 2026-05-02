import requests

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().strip('"').strip("'").lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "na", "n/a", "none", "null", ""
    }
    return s in placeholders

def validate_openai_key(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("sk-"):
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get("https://api.openai.com/v1/models", headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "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"
        if leaked_secret:
            findings.append(validate_openai_key(leaked_secret))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")