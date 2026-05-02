import re
import sys

import requests


def validate_huggingface_token(token: str, timeout: float = 5.0) -> bool:
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token or ""):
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
        # For other statuses, treat as invalid (avoid false VALID)
        return False
    except Exception:
        return False


def main() -> None:
    found = []

    # Extracted from provided file content
    hf_token = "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"
    found.append(("huggingface_token", hf_token))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, val in found:
        ok = False
        try:
            if kind == "huggingface_token":
                ok = validate_huggingface_token(val)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID instead of raising.
        sys.stdout.write("[INVALID]\n")