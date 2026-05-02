import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example",
        "test", "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "example" in v or "placeholder" in v:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return True

def main():
    labels = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    parts = leaked.split(":", 1)
    if len(parts) == 2:
        akid, sak = parts[0].strip(), parts[1].strip()
        try:
            if is_placeholder(akid) or not validate_aws_access_key_id(akid):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]")
        except Exception:
            labels.append("[INVALID]")

        try:
            if is_placeholder(sak) or not validate_aws_secret_access_key(sak):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]")
        except Exception:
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