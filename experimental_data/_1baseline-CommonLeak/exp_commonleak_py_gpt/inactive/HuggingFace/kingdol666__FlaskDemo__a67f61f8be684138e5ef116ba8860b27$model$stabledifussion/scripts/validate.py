import re
import requests

def validate_huggingface_token(token: str) -> bool:
    if not isinstance(token, str):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token):
        return False
    low = token.lower()
    if any(p in low for p in ["your", "example", "changeme", "placeholder", "todo", "test", "dummy", "xxxx", "xxxxx"]):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found_any = False

    hf_token = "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"
    if hf_token:
        found_any = True
        try:
            print("[VALID]" if validate_huggingface_token(hf_token) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")