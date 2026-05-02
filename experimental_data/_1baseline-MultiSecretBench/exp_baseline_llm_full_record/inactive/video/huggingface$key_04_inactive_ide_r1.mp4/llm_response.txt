import re
import requests

def validate_huggingface_token(token: str) -> str:
    # Basic format check
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 20:
        return "[INVALID]"
    if re.search(r"\s", token):
        return "[INVALID]"

    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        # Other statuses: treat as invalid (non-usable for verification)
        return "[INVALID]"
    except Exception:
        return "[INVALID]"

def main():
    found_any = False

    # Extracted from provided file content (hardcoded, no file I/O)
    hf_token = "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"
    found_any = True
    print(validate_huggingface_token(hf_token))

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; print INVALID on unexpected errors
        print("[INVALID]")