import requests

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "dummy", "sample"
    }
    return v in placeholders or v.startswith("your_") or "placeholder" in v

def validate_hf_token(token):
    if not token.startswith("hf_") or len(token) < 10:
        return False
    if is_placeholder(token):
        return False
    try:
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if resp.status_code == 200:
            return True
        if resp.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        leaked_secret = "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"
        findings.append(("huggingface_token", leaked_secret))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "huggingface_token":
                    print("[VALID]" if validate_hf_token(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")