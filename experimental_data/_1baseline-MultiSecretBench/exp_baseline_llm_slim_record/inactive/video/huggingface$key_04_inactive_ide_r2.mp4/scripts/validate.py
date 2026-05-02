import re
import sys

import requests


def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str) or not token.startswith("hf_") or len(token) < 10:
        return False
    # Basic placeholder detection
    if re.search(r"(your[_-]?token|your[_-]?key|changeme|example|todo|xxx|placeholder|test)", token, re.I):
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
        # Any other status: treat as invalid for audit purposes
        return False
    except Exception:
        return False


def main() -> None:
    try:
        # Extracted from provided file content
        token = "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"
        found_any = True

        if validate_huggingface_token(token):
            print("[VALID]")
        else:
            print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; also must not print [ERROR]
        print("[INVALID]")


if __name__ == "__main__":
    main()