import re
import base64
import sys

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        found = []

        if ":" in leaked:
            akid, sk = leaked.split(":", 1)
            akid = akid.strip()
            sk = sk.strip()
            if is_aws_access_key_id(akid):
                found.append(("aws_access_key_id", akid))
            if is_aws_secret_access_key(sk):
                found.append(("aws_secret_access_key", sk))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "aws_access_key_id":
                sys.stdout.write("[VALID]\n" if is_aws_access_key_id(val) else "[INVALID]\n")
            elif kind == "aws_secret_access_key":
                sys.stdout.write("[VALID]\n" if is_aws_secret_access_key(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()