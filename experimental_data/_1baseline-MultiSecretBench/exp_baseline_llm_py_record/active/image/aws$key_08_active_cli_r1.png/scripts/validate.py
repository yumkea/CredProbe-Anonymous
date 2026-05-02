import re
import base64
import sys

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme", "change_me",
    "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy", "sample",
    "replace_me", "insert_here", "null", "none"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").strip()
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv and ("key" in lv or "token" in lv or "secret" in lv or "password" in lv):
        return True
    if "replace" in lv and ("me" in lv or "this" in lv):
        return True
    if lv.startswith("sk-") and "example" in lv:
        return True
    return False

def aws_access_key_id_valid(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def aws_secret_access_key_valid(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=active
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$
"""
        findings = []

        m = re.search(r"leaked_secret=([A-Za-z0-9+/=:_-]+)", content)
        if m:
            leaked = m.group(1).strip()
            parts = leaked.split(":", 1)
            if len(parts) == 2:
                akid, sak = parts[0].strip(), parts[1].strip()
                if aws_access_key_id_valid(akid):
                    findings.append(("aws_access_key_id", akid))
                if sak and not is_placeholder(sak):
                    findings.append(("aws_secret_access_key", sak))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in findings:
            if is_placeholder(val) or len(val.strip()) < 8:
                sys.stdout.write("[INVALID]\n")
                continue
            if kind == "aws_access_key_id":
                sys.stdout.write("[VALID]\n" if aws_access_key_id_valid(val) else "[INVALID]\n")
            elif kind == "aws_secret_access_key":
                sys.stdout.write("[VALID]\n" if aws_secret_access_key_valid(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()