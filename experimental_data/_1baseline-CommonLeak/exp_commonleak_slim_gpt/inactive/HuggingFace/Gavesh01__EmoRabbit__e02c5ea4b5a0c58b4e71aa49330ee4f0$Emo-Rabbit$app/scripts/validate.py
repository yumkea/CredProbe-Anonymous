import re
import requests

def validate_hf_token(token: str, timeout: float = 5.0) -> str:
    try:
        if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
            return "[INVALID]"
        url = "https://huggingface.co/api/whoami-v2"
        r = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=timeout)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    results = []

    hf_token = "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"
    results.append(validate_hf_token(hf_token))

    if not results:
        print("[NOT_FOUND]")
        return

    for res in results:
        print(res)

if __name__ == "__main__":
    main()