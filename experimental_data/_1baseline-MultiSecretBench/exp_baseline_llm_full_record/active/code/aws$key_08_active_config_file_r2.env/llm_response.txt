import re
import base64

AWS_ACCESS_KEY_ID = "AKIA6JPIPW7QDHGGKQWU"
AWS_SECRET_ACCESS_KEY = "188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "your-token-here",
    "todo", "tbd", "example", "sample", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
    "replace_me", "replace-me", "redacted", "dummy"
}

def is_placeholder(s: str) -> bool:
    t = s.strip().strip('"').strip("'").lower()
    if t in PLACEHOLDERS:
        return True
    if any(p in t for p in ["your_", "replace", "placeholder", "example", "dummy", "redact"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if is_placeholder(sak):
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=True)
    except Exception:
        return False
    return True

def main():
    results = []
    try:
        if validate_aws_access_key_id(AWS_ACCESS_KEY_ID):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    try:
        if validate_aws_secret_access_key(AWS_SECRET_ACCESS_KEY):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")