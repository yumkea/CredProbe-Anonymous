import re
import requests

def validate_hf_token(token: str) -> bool:
    try:
        url = "https://huggingface.co/api/whoami-v2"
        headers = {"Authorization": f"Bearer {token}"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    # Extracted from file content
    hf_token = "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"
    if re.fullmatch(r"hf_[A-Za-z0-9]{10,}", hf_token or ""):
        found.append(("hf_token", hf_token))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        ok = False
        try:
            if kind == "hf_token":
                ok = validate_hf_token(value)
            else:
                ok = False
        except Exception:
            ok = False
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")