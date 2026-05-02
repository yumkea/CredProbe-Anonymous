import re
import sys

import requests


TOKENS = [
    "hf_XmddEJlsqtyYKqqoyTjOdEizROg0ABRzgi",
    "hf_XmddEJlsqtyYKqqoyTjOdEizR0g0ABRzgi",
    "hf_XmddEJlsqtyYKqgoYtJ0dEizR0g0ABRzgi",
]


def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_token_here",
        "placeholder", "<placeholder>", "example", "test", "todo", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v):
        return True
    return False


def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if is_placeholder(token):
        return False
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


def main() -> None:
    try:
        found = []
        seen = set()
        for t in TOKENS:
            if t and t not in seen:
                seen.add(t)
                found.append(("hf_token", t))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            if kind == "hf_token":
                ok = validate_hf_token(val)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something goes wrong, treat as invalid for one detected item if any, else not found.
        try:
            if TOKENS:
                print("[INVALID]")
            else:
                print("[NOT_FOUND]")
        except Exception:
            pass


if __name__ == "__main__":
    main()