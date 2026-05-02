import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo", "tbd",
        "<placeholder>", "placeholder", "example", "sample", "test", "xxx", "redacted",
        "replace_me", "dummy"
    ]
    if v in placeholders:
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
    if is_placeholder(s):
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        pass
    return True

def main():
    # Embedded file content snippet containing credential
    credential_line = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    findings = []

    m = re.search(r"\b(AKIA[0-9A-Z]{16})\b\s*:\s*([A-Za-z0-9/+=]{30,50})\b", credential_line)
    if m:
        akid = m.group(1)
        sak = m.group(2)
        findings.append(("aws_akid", akid))
        findings.append(("aws_sak", sak))

    outputs = []
    for kind, val in findings:
        try:
            if kind == "aws_akid":
                outputs.append("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
            elif kind == "aws_sak":
                outputs.append("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")