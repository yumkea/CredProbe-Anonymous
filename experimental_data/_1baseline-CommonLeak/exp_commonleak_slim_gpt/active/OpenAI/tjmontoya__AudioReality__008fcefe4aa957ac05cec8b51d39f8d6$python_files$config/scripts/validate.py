import re
import base64
import json
import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
        "placeholder", "example", "sample", "test", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"[x\*]{6,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_openai_key(key: str) -> bool:
    if not isinstance(key, str) or len(key) < 20 or not key.startswith("sk-") or is_placeholder(key):
        return False
    try:
        r = requests.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"},
            timeout=5,
        )
        if r.status_code == 200:
            return True
        if r.status_code in (401, 403):
            return False
        return False
    except Exception:
        return False

def validate_google_api_key_format(key: str) -> bool:
    # Per requirements: format check only; allow hyphen/underscore
    if not isinstance(key, str) or is_placeholder(key):
        return False
    if not key.startswith("AIza"):
        return False
    if len(key) != 39:
        return False
    if not re.fullmatch(r"AIza[0-9A-Za-z\-_]{35}", key):
        return False
    return True

def validate_generic_api_key(key: str) -> bool:
    # No known service. Use conservative checks: non-placeholder, hexish length >= 20.
    if not isinstance(key, str) or is_placeholder(key):
        return False
    s = key.strip()
    if len(s) < 20:
        return False
    if re.fullmatch(r"[0-9a-fA-F]{32,80}", s):
        return True
    # Otherwise too uncertain
    return False

def main():
    try:
        found = []

        gpt_api_key = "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"
        clp_int_api_key = "ac37eca7ce769850a8c17bbbc9ab8e8e8658c9ba"
        streetview_api_key = "AIzaSyBIvRdrpXd-Yi86P-dyaDlZwcneBmhzIkY"

        # Detect and validate
        if isinstance(gpt_api_key, str) and gpt_api_key:
            found.append(("openai", gpt_api_key))
        if isinstance(clp_int_api_key, str) and clp_int_api_key:
            found.append(("generic_key", clp_int_api_key))
        if isinstance(streetview_api_key, str) and streetview_api_key:
            found.append(("google_api_key", streetview_api_key))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "openai":
                    ok = validate_openai_key(val)
                elif kind == "google_api_key":
                    ok = validate_google_api_key_format(val)
                elif kind == "generic_key":
                    ok = validate_generic_api_key(val)
                else:
                    ok = False
                print("[VALID]" if ok else "[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for unexpected errors (since something was attempted)
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()