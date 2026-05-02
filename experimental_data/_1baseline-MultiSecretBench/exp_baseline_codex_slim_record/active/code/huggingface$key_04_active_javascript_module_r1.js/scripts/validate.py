import requests

def validate_hf_token(token):
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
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
    results = []
    try:
        hf_token = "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"
        is_valid = validate_hf_token(hf_token)
        results.append("[VALID]" if is_valid else "[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for line in results:
            print(line)