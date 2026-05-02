import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "null", "none", "apikey",
        "api_key", "token", "secret"
    }
    return v in placeholders or "your_" in v or "placeholder" in v

def validate_huggingface_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("hf_") or len(token) < 20:
        return "[INVALID]"
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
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
        findings = []
        hf_token = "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"
        findings.append(validate_huggingface_token(hf_token))
        if not findings:
            print("[NOT_FOUND]")
        else:
            for r in findings:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")