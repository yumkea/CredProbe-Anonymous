import re
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "null", "none"
    ]
    if v in placeholders:
        return True
    if "your" in v and "key" in v:
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(secret: str) -> bool:
    s = secret.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=True)
        return True
    except Exception:
        return False

def main():
    labels = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    if leaked and ":" in leaked:
        akid, sak = leaked.split(":", 1)
        if validate_aws_access_key_id(akid) and not is_placeholder(akid):
            labels.append("[VALID]")
        else:
            labels.append("[INVALID]")

        if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
            labels.append("[VALID]")
        else:
            labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")