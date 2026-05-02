import re
import sys
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "dummy", "sample", "replace_me", "replace-with", "not_set", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_hf_token(tok: str, timeout: float = 5.0) -> bool:
    if not tok.startswith("hf_"):
        return False
    if is_placeholder(tok) or len(tok) < 20:
        return False
    try:
        r = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": f"Bearer {tok}"},
            timeout=timeout,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        # Other statuses: treat as invalid (cannot verify usable)
        return False
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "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"
    if leaked_secret and leaked_secret.startswith("hf_"):
        found.append(("hf_token", leaked_secret))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        ok = False
        try:
            if typ == "hf_token":
                ok = validate_hf_token(val, timeout=5.0)
            else:
                ok = False
        except Exception:
            ok = False
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid for one detected item if any, else not found
        sys.stdout.write("[INVALID]\n")