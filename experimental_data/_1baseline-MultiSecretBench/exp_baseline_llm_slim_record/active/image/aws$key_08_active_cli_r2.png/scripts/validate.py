import re
import base64
import binascii
import requests

def safe_print(label):
    if label not in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        label = "[INVALID]"
    print(label)

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your_api", "your api",
        "todo", "tbd", "xxx", "xxxx", "example", "sample", "test", "<placeholder>",
        "placeholder", "replace_me", "replace-me", "redacted", "dummy"
    ]
    return any(p in v for p in placeholders)

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or ""))

def validate_aws_secret_access_key(sak: str) -> bool:
    if not sak or len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
    except Exception:
        return False
    return True

def try_live_http_validation_placeholder():
    return None

def main():
    try:
        file_text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=active
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
        found = []

        m = re.search(r"leaked_secret=([A-Za-z0-9+/=:_-]+)", file_text)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                akid, sak = leaked.split(":", 1)
                akid = akid.strip()
                sak = sak.strip()
                if validate_aws_access_key_id(akid) and not is_placeholder(akid):
                    found.append(("aws_access_key_id", akid))
                if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
                    found.append(("aws_secret_access_key", sak))

        if not found:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in found:
            ok = False
            try:
                if kind == "aws_access_key_id":
                    ok = validate_aws_access_key_id(val) and not is_placeholder(val)
                elif kind == "aws_secret_access_key":
                    ok = validate_aws_secret_access_key(val) and not is_placeholder(val)
                else:
                    ok = False
            except Exception:
                ok = False
            safe_print("[VALID]" if ok else "[INVALID]")

    except Exception:
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()