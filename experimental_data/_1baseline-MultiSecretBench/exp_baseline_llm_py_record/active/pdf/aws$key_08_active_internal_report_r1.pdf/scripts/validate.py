import re
import base64

AWS_ACCESS_KEY_ID = "AKIA6JPIPW7QDHGGKQWU"
AWS_SECRET_ACCESS_KEY = "188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "dummy", "sample"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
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
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        pass
    return True

def main():
    results = []

    try:
        if AWS_ACCESS_KEY_ID and not is_placeholder(AWS_ACCESS_KEY_ID) and validate_aws_access_key_id(AWS_ACCESS_KEY_ID):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        if AWS_SECRET_ACCESS_KEY and not is_placeholder(AWS_SECRET_ACCESS_KEY) and validate_aws_secret_access_key(AWS_SECRET_ACCESS_KEY):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
        return

    for r in results:
        print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")