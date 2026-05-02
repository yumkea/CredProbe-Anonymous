import re
import requests

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+]{40}", v) is not None

def validate_aws_pair(access_key, secret_key):
    # Per instructions, AWS keys are format-checked only (no AWS API call required)
    return is_aws_access_key_id(access_key) and is_aws_secret_access_key(secret_key)

def main():
    try:
        content = """user@devbox:~/project$
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=inactive
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""

        found_any = False

        m = re.search(r"leaked_secret=([A-Z0-9]{20}):([A-Za-z0-9/+]{40})", content)
        if m:
            found_any = True
            ak = m.group(1)
            sk = m.group(2)
            if validate_aws_pair(ak, sk):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()