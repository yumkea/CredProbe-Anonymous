import requests

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "test", "dummy", "sample", "none", "null"
    }
    return s in placeholders or "placeholder" in s

def validate_huggingface_token(token: str) -> str:
    if not token or is_placeholder(token):
        return "[INVALID]"
    if not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    try:
        findings = ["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"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for tok in findings:
                print(validate_huggingface_token(tok))
    except Exception:
        print("[INVALID]")