import requests

def is_placeholder(value):
    v = value.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "your_api_key_here", "placeholder", "dummy"
    }
    return v in placeholders

def validate_huggingface_token(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("hf_") or len(token) < 20:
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
        findings = [
            ("huggingface_token", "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"),
        ]

        if not findings:
            print("[NOT_FOUND]")
        else:
            for ftype, value in findings:
                if ftype == "huggingface_token":
                    print("[VALID]" if validate_huggingface_token(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")