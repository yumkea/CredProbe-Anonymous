import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

if __name__ == "__main__":
    try:
        text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=active
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""

        findings = []
        m = re.search(r"leaked_secret=([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", text)
        if m:
            findings.append(("aws_access_key_id", m.group(1)))
            findings.append(("aws_secret_access_key", m.group(2)))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for kind, value in findings:
                if kind == "aws_access_key_id":
                    print("[VALID]" if is_valid_aws_access_key_id(value) else "[INVALID]")
                elif kind == "aws_secret_access_key":
                    print("[VALID]" if is_valid_aws_secret_access_key(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")