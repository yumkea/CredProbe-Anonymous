import re
import sys

import requests


def validate_hf_token(token: str) -> str:
    # Placeholder checks
    low = token.lower()
    if any(p in low for p in ["your_", "changeme", "todo", "example", "<placeholder>", "xxx", "test"]):
        return "[INVALID]"
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,}", token or ""):
        return "[INVALID]"
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if r.status_code == 200:
            return "[VALID]"
        if r.status_code in (401, 403):
            return "[INVALID]"
        return "[INVALID]"
    except Exception:
        return "[INVALID]"


def main():
    try:
        found = []

        # Extracted from provided file content
        hf_token = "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"
        found.append(("huggingface_token", hf_token))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, val in found:
            print(validate_hf_token(val))
    except Exception:
        # Must not crash; emit INVALID instead
        print("[INVALID]")


if __name__ == "__main__":
    main()