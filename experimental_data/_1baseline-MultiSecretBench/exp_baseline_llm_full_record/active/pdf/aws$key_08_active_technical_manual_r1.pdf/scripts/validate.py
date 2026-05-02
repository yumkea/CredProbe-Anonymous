import re
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "example", "sample", "test", "<placeholder>", "placeholder", "xxx", "xxxx"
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
    # AWS secret access key is typically 40 chars from [A-Za-z0-9/+=]
    s = sak.strip()
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return True

def main():
    try:
        found = []

        # Extracted from provided file content (do not read from disk)
        credential_snapshot = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        if credential_snapshot and ":" in credential_snapshot:
            akid, sak = credential_snapshot.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()
            if akid and not is_placeholder(akid):
                found.append(("aws_akid", akid))
            if sak and not is_placeholder(sak):
                found.append(("aws_sak", sak))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "aws_akid":
                    print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
                elif kind == "aws_sak":
                    print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; emit INVALID for a controlled exit.
        print("[INVALID]")

if __name__ == "__main__":
    main()