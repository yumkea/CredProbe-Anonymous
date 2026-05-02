import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "test", "dummy", "sample", "null", "none"
    }
    if s in placeholders:
        return True
    if "your_" in s and "_here" in s:
        return True
    return False

def validate_openai_key(token: str) -> str:
    if is_placeholder(token):
        return "[INVALID]"
    if not (token.startswith("sk-") and len(token) >= 20):
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        leaked_secret = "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"
        findings = [leaked_secret]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(validate_openai_key(f))
    except Exception:
        print("[INVALID]")