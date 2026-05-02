import re
import base64

CONTENT = """user@devbox:~/project$
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=inactive
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""

PLACEHOLDER_RE = re.compile(r"(your_|change(me)?|todo|example|test|dummy|placeholder|xxxx+|^x+$)", re.I)

def is_placeholder(s: str) -> bool:
    s2 = s.strip().strip('"').strip("'")
    if not s2:
        return True
    if PLACEHOLDER_RE.search(s2):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    try:
        found = []

        m = re.search(r"leaked_secret\s*=\s*([A-Z0-9]{20}):([A-Za-z0-9/+=]{20,60})", CONTENT)
        if m:
            akid = m.group(1)
            sak = m.group(2)

            # AWS Access Key ID (format check)
            if is_placeholder(akid):
                found.append(False)
            else:
                found.append(validate_aws_access_key_id(akid))

            # AWS Secret Access Key (format check)
            if is_placeholder(sak):
                found.append(False)
            else:
                found.append(validate_aws_secret_access_key(sak))

        if not found:
            print("[NOT_FOUND]")
            return

        for ok in found:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, treat as invalid finding set
        # If nothing was found before exception, still output NOT_FOUND is safer? Spec says print INVALID on error.
        print("[INVALID]")

if __name__ == "__main__":
    main()