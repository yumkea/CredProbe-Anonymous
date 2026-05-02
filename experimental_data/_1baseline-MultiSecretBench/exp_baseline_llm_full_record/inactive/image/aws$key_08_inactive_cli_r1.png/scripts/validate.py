import re
import base64
import binascii

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "example", "test", "sample", "<placeholder>", "placeholder", "xxx",
        "redacted", "none", "null"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(sk: str) -> bool:
    s = sk.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except (binascii.Error, ValueError):
        pass
    return True

def main():
    found_any = False
    outputs = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sk = m.group(2)
        found_any = True

        if is_placeholder(akid) or not validate_aws_access_key_id(akid):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]")

        if is_placeholder(sk) or not validate_aws_secret_access_key(sk):
            outputs.append("[INVALID]")
        else:
            outputs.append("[VALID]")

    if not found_any:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")