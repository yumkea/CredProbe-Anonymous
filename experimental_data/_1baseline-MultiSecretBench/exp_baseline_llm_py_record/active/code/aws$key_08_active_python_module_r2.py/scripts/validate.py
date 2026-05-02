import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "todo",
        "example", "test", "<placeholder>", "placeholder", "xxx", "xxxx", "null", "none"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") or v.endswith("_here"):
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
    labels = []
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        parts = leaked.split(":", 1)
        if len(parts) == 2:
            akid, sak = parts[0].strip(), parts[1].strip()
            if not is_placeholder(akid) and validate_aws_access_key_id(akid):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")

            if not is_placeholder(sak) and validate_aws_secret_access_key(sak):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
        else:
            # Treat the leaked string as a generic secret if it doesn't parse
            if (not is_placeholder(leaked)) and len(leaked.strip()) >= 8:
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
    except Exception:
        labels = ["[INVALID]"]

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    main()