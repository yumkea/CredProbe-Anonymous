import requests
import re

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,200}", token or ""):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    try:
        found_any = False
        results = []

        hf_token = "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"
        found_any = True
        results.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in results:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()