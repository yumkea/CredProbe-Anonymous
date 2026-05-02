import re
import sys

import requests


def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str) or not token:
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{10,}", token):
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


def main() -> int:
    tokens = [
        "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
        "hf_XmddEJlsqtyYKqqoyTj0dEizR0g0ABRzgi",
        "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
        "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
    ]

    found_any = False
    for tok in tokens:
        if tok:
            found_any = True
            try:
                ok = validate_hf_token(tok)
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print("[INVALID]")
        sys.exit(0)