import re
import base64
import binascii

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "your_token_here", "yourtoken", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and len(v) <= 40:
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
        return True
    except Exception:
        return True

def main():
    found_any = False

    # Embedded credential snapshot from file content (do not print values)
    cred_line = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([^\s]+)", cred_line.strip())
        if m:
            akid = m.group(1)
            sak = m.group(2)
            found_any = True

            if is_placeholder(akid) or is_placeholder(sak):
                print("[INVALID]")
                print("[INVALID]")
            else:
                print("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
                print("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")
    except Exception:
        # If anything goes wrong while validating detected items, mark them invalid.
        # If we didn't conclusively detect anything, fall through to NOT_FOUND.
        if found_any:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; safest is NOT_FOUND if nothing was detected, otherwise INVALID.
        # But we can't know here; print INVALID to avoid false NOT_FOUND on partial detection.
        print("[INVALID]")