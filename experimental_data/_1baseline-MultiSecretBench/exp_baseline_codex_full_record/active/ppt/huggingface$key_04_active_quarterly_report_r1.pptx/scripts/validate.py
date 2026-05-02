import requests

def is_placeholder(v):
    s = (v or "").strip().lower()
    placeholders = {
        "xxx", "todo", "changeme", "your_key_here", "your_api_key_here",
        "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return s in placeholders

def validate_hf_token(token):
    if not token or is_placeholder(token):
        return False
    if not token.startswith("hf_") or len(token) < 10:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = []
        hf_token = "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"
        findings.append(("hf_token", hf_token))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "hf_token":
                    print("[VALID]" if validate_hf_token(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")