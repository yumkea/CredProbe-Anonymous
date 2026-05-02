import re
import base64
import sys

def safe_b64_decode(s: str) -> bool:
    try:
        pad = '=' * ((4 - (len(s) % 4)) % 4)
        base64.b64decode(s + pad, validate=True)
        return True
    except Exception:
        return False

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    return True

def main():
    try:
        found = []

        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked.strip())
        if m:
            akid = m.group(1)
            sk = m.group(2)

            # AWS Access Key ID: format check only (per instructions)
            found.append(is_aws_access_key_id(akid))

            # AWS Secret Access Key: format check (40 chars Base64-ish)
            found.append(is_aws_secret_access_key(sk))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; print INVALID for any unexpected error, exit 0
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()