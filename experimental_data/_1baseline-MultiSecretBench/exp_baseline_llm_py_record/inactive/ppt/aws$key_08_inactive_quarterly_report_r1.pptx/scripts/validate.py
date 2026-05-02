import re, base64, sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key", "your-key", "your_api_key", "your api key",
        "your_secret", "your secret", "todo", "tbd", "xxx", "example", "test", "<placeholder>"
    ]
    return any(p in s2 for p in placeholders) or s2 in {"", "null", "none", "undefined"}

def valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def valid_aws_secret_access_key(s: str) -> bool:
    v = s.strip()
    if len(v) != 40:
        return False
    # AWS secret access keys are typically base64-ish charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", v):
        return False
    try:
        base64.b64decode(v + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    found = []
    # Embedded extracted value from provided file content:
    credential_line = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        if ":" in credential_line:
            akid, sak = credential_line.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            if valid_aws_access_key_id(akid):
                found.append(("aws_access_key_id", akid))
            if valid_aws_secret_access_key(sak):
                found.append(("aws_secret_access_key", sak))
            elif sak and not is_placeholder(sak):
                # Looks like intended secret, but fails format validation
                found.append(("aws_secret_access_key_invalid", sak))
    except Exception:
        # swallow, handled below
        pass

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "aws_access_key_id":
                print("[VALID]" if valid_aws_access_key_id(value) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                print("[VALID]" if valid_aws_secret_access_key(value) else "[INVALID]")
            else:
                # invalid-format secret candidate
                if is_placeholder(value):
                    print("[INVALID]")
                else:
                    print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)