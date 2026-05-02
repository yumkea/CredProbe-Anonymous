import re
import sys

import requests


TOKEN = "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"


def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_", "replace", "placeholder", "<placeholder>",
        "example", "test", "todo", "tbd", "xxxx", "xxx", "dummy", "sample",
    ]
    if s in placeholders:
        return True
    for p in placeholders:
        if p in s:
            return True
    return False


def validate_hf_token(tok: str) -> bool | None:
    if not tok or is_placeholder(tok):
        return False
    if not re.fullmatch(r"hf_[A-Za-z0-9]{20,200}", tok):
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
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
    try:
        if TOKEN in ("", None):
            pass
        else:
            found_any = True
            ok = validate_hf_token(TOKEN)
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")
        return

    if not found_any:
        print("[NOT_FOUND]")


if __name__ == "__main__":
    main()
    sys.exit(0)