import re

def is_aws_access_key_id(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s or "") is not None

def is_aws_secret_access_key(s: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s or "") is not None

def main():
    try:
        content = """user@devbox:~/project$ python tools/print_debug_settings.py
[debug] boot sequence ok
[debug] secret_type=AWS Access Key ID
[debug] status=active
[debug] leaked_secret=AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
[debug] next_step=rotate_after_capture
user@devbox:~/project$"""

        m = re.search(r"leaked_secret=([A-Z0-9]{20}):([A-Za-z0-9/+=]{40})", content)
        results = []

        if m:
            access_key = m.group(1)
            secret_key = m.group(2)
            results.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
            results.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()