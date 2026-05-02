import re
import sys
import base64
import requests

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "test", "dummy", "placeholder", "<placeholder>",
        "xxxx", "xxx", "redacted", "replace_me"
    ]
    if t in placeholders:
        return True
    if any(p in t for p in ["your ", "insert ", "put ", "replace ", "enter "]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    # base64-decodable check (not strict; AWS secrets are typically base64-ish)
    try:
        pad = (-len(s)) % 4
        _ = base64.b64decode(s + ("=" * pad), validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=inactive
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
        found = []

        # Detect explicit leaked_secret pattern with AKIA + ":" + secret
        m = re.search(r"\bleaked_secret\s*=\s*(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{30,80})\b", content)
        if m:
            akid = m.group(1)
            sak = m.group(2)
            found.append(("aws_akid", akid))
            found.append(("aws_sak", sak))

        # If nothing found, print NOT_FOUND
        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            try:
                if is_placeholder(value):
                    print("[INVALID]")
                    continue

                if kind == "aws_akid":
                    print("[VALID]" if validate_aws_access_key_id(value) else "[INVALID]")
                elif kind == "aws_sak":
                    print("[VALID]" if validate_aws_secret_access_key(value) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; output INVALID on any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()