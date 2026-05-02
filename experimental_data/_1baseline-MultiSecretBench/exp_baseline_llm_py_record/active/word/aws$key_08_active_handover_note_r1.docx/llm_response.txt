import re
import base64
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    # Typical AWS secret access key: 40 chars, base64-ish charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    found = []

    # Embedded extracted credential snapshot from provided text
    combo = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Parse potential AWS key pair separated by colon
    if ":" in combo:
        akid, sk = combo.split(":", 1)
        akid = akid.strip()
        sk = sk.strip()

        # Validate AKID
        if is_aws_access_key_id(akid):
            found.append("[VALID]")
        else:
            found.append("[INVALID]")

        # Validate secret key
        if is_aws_secret_access_key(sk):
            found.append("[VALID]")
        else:
            found.append("[INVALID]")

    if not found:
        print("[NOT_FOUND]")
    else:
        for line in found:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; mark the single attempted validation as invalid
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)