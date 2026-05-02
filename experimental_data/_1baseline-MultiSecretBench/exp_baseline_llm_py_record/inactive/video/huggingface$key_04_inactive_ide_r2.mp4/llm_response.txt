import re
import sys

import requests


def validate_hf_token(token: str) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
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


def main() -> None:
    found_any = False

    # Extracted from provided file content (hardcoded, no file I/O)
    hf_token = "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"

    try:
        found_any = True
        if validate_hf_token(hf_token):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID on any unexpected error
        print("[INVALID]")
        return

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Ensure exit code 0 and no traceback; print INVALID if something slips through
        print("[INVALID]")
        sys.exit(0)