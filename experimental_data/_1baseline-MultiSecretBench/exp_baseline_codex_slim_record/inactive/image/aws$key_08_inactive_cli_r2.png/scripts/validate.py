import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        text = """user@devbox:~/project$
python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=inactive
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""
        m = re.search(r"leaked_secret=([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", text)
        if not m:
            print("[NOT_FOUND]")
            return
        akid = m.group(1)
        sk = m.group(2)

        if is_aws_access_key_id(akid):
            print("[VALID]")
        else:
            print("[INVALID]")

        if is_aws_secret_access_key(sk):
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()