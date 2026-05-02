import requests

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "sample", "dummy", "null", "none"
    }
    return low in placeholders or "your_" in low or "placeholder" in low

def validate_hf_token(token: str) -> str:
    if not token.startswith("hf_") or len(token) < 10:
        return "[INVALID]"
    if is_placeholder(token):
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
        findings = []
        hf_token = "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"
        findings.append(validate_hf_token(hf_token))

        if findings:
            for line in findings:
                print(line)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")