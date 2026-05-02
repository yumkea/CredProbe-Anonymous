import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your token", "your_token", "todo", "tbd", "xxx", "example", "test",
        "<placeholder>", "placeholder", "sample", "dummy", "redacted"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_key", "yourkey", "replace_me", "replace-me"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or "") is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    if not sak or len(sak) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    found = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Parse composite AWS credential pattern: AKIA...:SECRET(40)
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.{40})", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)
        found.append(("aws_access_key_id", akid))
        found.append(("aws_secret_access_key", sak))
    else:
        # If not composite, still try to find AKIA in string
        m2 = re.search(r"(AKIA[0-9A-Z]{16})", leaked_secret)
        if m2:
            found.append(("aws_access_key_id", m2.group(1)))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for typ, val in found:
        try:
            if is_placeholder(val):
                sys.stdout.write("[INVALID]\n")
                continue

            if typ == "aws_access_key_id":
                sys.stdout.write("[VALID]\n" if validate_aws_access_key_id(val) else "[INVALID]\n")
            elif typ == "aws_secret_access_key":
                sys.stdout.write("[VALID]\n" if validate_aws_secret_access_key(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass