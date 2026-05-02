import re
import requests

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    outputs = []

    # Extracted from file
    hf_token = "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"

    # Detect token conservatively
    if re.fullmatch(r"hf_[A-Za-z0-9]{10,}", hf_token or ""):
        outputs.append("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding if something goes wrong.
        # If there were no findings before exception, still avoid printing ERROR per instructions.
        print("[INVALID]")