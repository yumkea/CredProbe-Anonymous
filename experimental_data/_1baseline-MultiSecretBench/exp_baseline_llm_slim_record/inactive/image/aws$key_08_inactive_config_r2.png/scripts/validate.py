import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "sample", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if v.startswith("your_") or v.endswith("_here"):
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are typically base64-like charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        # base64 decodeability is a soft check; add padding if needed
        pad = (-len(s)) % 4
        base64.b64decode(s + ("=" * pad), validate=False)
        return True
    except Exception:
        return False

def main():
    findings = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb".strip()
    if leaked_secret and ":" in leaked_secret:
        akid, sak = leaked_secret.split(":", 1)
        akid = akid.strip()
        sak = sak.strip()

        if validate_aws_access_key_id(akid) and not is_placeholder(akid):
            findings.append(("aws_access_key_id", akid))
        else:
            findings.append(("aws_access_key_id_invalid", akid))

        if validate_aws_secret_access_key(sak) and not is_placeholder(sak):
            findings.append(("aws_secret_access_key", sak))
        else:
            findings.append(("aws_secret_access_key_invalid", sak))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(value) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                print("[VALID]" if validate_aws_secret_access_key(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            # Must not crash; print INVALID for a single unknown failure.
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)