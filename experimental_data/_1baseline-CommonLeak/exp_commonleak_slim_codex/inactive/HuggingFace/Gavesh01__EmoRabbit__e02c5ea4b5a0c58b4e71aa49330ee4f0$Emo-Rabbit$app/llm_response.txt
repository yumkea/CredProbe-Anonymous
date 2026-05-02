import re
import requests

def validate_hf_token(token):
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
            return "[INVALID]"
        resp = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.status_code == 200:
            return "[VALID]"
        if resp.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    token = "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"
    results.append(validate_hf_token(token))
    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)