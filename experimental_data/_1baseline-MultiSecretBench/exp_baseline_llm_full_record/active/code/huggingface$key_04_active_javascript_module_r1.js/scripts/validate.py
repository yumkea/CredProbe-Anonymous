import re
import requests

def validate_hf_token(token: str, timeout: int = 5) -> bool:
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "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"
    if re.fullmatch(r"hf_[A-Za-z0-9]{20,}", leaked_secret or ""):
        found.append(("huggingface_token", leaked_secret))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "huggingface_token":
                ok = validate_hf_token(value)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()