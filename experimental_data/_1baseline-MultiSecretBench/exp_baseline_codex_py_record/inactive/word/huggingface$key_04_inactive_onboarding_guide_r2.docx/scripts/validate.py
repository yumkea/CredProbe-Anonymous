import requests

def is_placeholder(value: str) -> bool:
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "sample", "none", "null"
    }
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 32:
            return True
    return False

def validate_huggingface_token(token: str) -> str:
    try:
        if not token.startswith("hf_") or len(token) < 10:
            return "[INVALID]"
        if is_placeholder(token):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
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
        hf_token = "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"
        findings.append(validate_huggingface_token(hf_token))
        if findings:
            for item in findings:
                print(item)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")