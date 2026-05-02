import requests

def is_placeholder(v: str) -> bool:
    if not v:
        return True
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders

def validate_huggingface_token(token: str) -> str:
    try:
        if not token or is_placeholder(token):
            return "[INVALID]"
        if not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get("https://huggingface.co/api/whoami-v2", headers=headers, timeout=5)
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "hf_XmddEJlsqtyYKqqoyTj0dEizR0gOABRzgi"

        if leaked_secret.startswith("hf_"):
            findings.append(validate_huggingface_token(leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r)
    except Exception:
        print("[INVALID]")