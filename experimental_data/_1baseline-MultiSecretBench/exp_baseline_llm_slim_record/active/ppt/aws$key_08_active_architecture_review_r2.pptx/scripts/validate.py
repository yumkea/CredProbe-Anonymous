import re, base64, sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme","change_me","your_key_here","your_api_key_here","todo","tbd","xxx","xxxx","example",
        "<placeholder>","placeholder","test","dummy","sample","replace_me","replace-me"
    ]
    return (not s2) or any(p in s2 for p in placeholders)

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are typically 40 chars from [A-Za-z0-9/+=]
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        found = []

        credential_line = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        # Parse AWS key id + secret access key pair
        if ":" in credential_line:
            akid, sak = credential_line.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()
            if validate_aws_access_key_id(akid):
                found.append(True)
            else:
                found.append(False)
            if (not is_placeholder(sak)) and validate_aws_secret_access_key(sak):
                found.append(True)
            else:
                found.append(False)

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            for ok in found:
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID as required
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()