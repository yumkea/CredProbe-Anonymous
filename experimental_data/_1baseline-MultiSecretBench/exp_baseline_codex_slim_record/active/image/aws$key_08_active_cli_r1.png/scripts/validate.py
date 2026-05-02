import re
import requests

def is_aws_access_key_id(s):
    return re.fullmatch(r'AKIA[0-9A-Z]{16}', s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r'[A-Za-z0-9/+=]{40}', s) is not None

def validate_aws_pair(access_key, secret_key):
    if not is_aws_access_key_id(access_key):
        return "[INVALID]"
    if not is_aws_secret_access_key(secret_key):
        return "[INVALID]"
    return "[VALID]"

def main():
    outputs = []
    try:
        text = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=active
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""

        m = re.search(r'leaked_secret=([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})', text)
        if m:
            access_key = m.group(1)
            secret_key = m.group(2)
            outputs.append(validate_aws_pair(access_key, secret_key))

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()