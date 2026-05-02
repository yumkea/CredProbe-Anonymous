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
    if v in {"", "null", "none", "nil"}:
        return True
    bad = ["changeme", "change_me", "your_", "example", "sample", "test", "todo", "xxx", "<placeholder>", "placeholder"]
    return any(b in v for b in bad)

def validate_hf_token(token: str, timeout: float = 5.0) -> bool:
    if not isinstance(token, str):
        return False
    if is_placeholder(token):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", token):
        return False
    url = "https://huggingface.co/api/whoami-v2"
    headers = {"Authorization": f"Bearer {token}"}
    try:
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def main() -> None:
    found_any = False
    for tok in TOKENS:
        if not tok or not isinstance(tok, str):
            continue
        found_any = True
        try:
            ok = validate_hf_token(tok)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")
    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass