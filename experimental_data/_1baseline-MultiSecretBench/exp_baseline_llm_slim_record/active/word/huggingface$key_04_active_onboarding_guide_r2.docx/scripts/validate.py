import re
import sys
import requests

def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return False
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
    try:
        found = []

        # Extracted from provided file content
        hf_token = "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"
        found.append(("huggingface_token", hf_token))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            ok = False
            try:
                if kind == "huggingface_token":
                    ok = validate_huggingface_token(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected failure
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()