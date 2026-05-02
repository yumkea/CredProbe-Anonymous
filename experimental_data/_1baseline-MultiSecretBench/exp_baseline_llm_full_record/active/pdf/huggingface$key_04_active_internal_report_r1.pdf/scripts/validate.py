import re
import sys
import requests

TOKEN = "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"

def validate_huggingface_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token or ""):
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
    try:
        found_any = False

        if TOKEN:
            found_any = True
            ok = validate_huggingface_token(TOKEN)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)