import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your_api_key_here",
        "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "null", "none"
    ]
    if v in placeholders:
        return True
    if all(c in "x*-" for c in v) and len(v) >= 3:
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
        return False

def main():
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        findings = []

        if leaked and not is_placeholder(leaked) and ":" in leaked:
            akid, sak = leaked.split(":", 1)
            findings.append(("aws_access_key_id", akid))
            findings.append(("aws_secret_access_key", sak))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            ok = False
            try:
                if kind == "aws_access_key_id":
                    ok = validate_aws_access_key_id(val)
                elif kind == "aws_secret_access_key":
                    ok = validate_aws_secret_access_key(val)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)