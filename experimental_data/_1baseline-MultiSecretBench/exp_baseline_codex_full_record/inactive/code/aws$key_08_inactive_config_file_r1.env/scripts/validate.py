import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

def main():
    try:
        content = """APP_NAME=shadowforge
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="inactive"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
FEATURE_CAPTURE=true
REQUEST_TIMEOUT=30
"""
        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if not m:
            print("[NOT_FOUND]")
            return
        leaked = m.group(1).strip()
        if ":" not in leaked:
            print("[INVALID]")
            return
        access_key, secret_key = leaked.split(":", 1)
        found = True

        if not found:
            print("[NOT_FOUND]")
            return

        if is_valid_aws_access_key_id(access_key):
            print("[VALID]")
        else:
            print("[INVALID]")

        if is_valid_aws_secret_access_key(secret_key):
            print("[VALID]")
        else:
            print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()