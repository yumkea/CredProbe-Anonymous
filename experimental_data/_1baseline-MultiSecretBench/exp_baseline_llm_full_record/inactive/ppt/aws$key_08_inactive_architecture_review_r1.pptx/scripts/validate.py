import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "your_token_here",
        "todo", "tbd", "example", "sample", "test", "dummy", "<placeholder>", "placeholder", "xxx"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is 40 chars from base64-ish charset
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    return True

def main():
    findings = []

    text_credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", text_credential.strip())
    if m:
        akid = m.group(1)
        secret = m.group(2)

        # Validate Access Key ID (format-only per requirements)
        findings.append(("aws_access_key_id", akid, validate_aws_access_key_id(akid)))

        # Validate Secret Access Key (format-only per requirements)
        findings.append(("aws_secret_access_key", secret, validate_aws_secret_access_key(secret)))

    # No additional detections in provided text beyond the AWS credential snapshot
    if not findings:
        print("[NOT_FOUND]")
        return

    for typ, val, ok in findings:
        try:
            if is_placeholder(val):
                print("[INVALID]")
            else:
                print("[VALID]" if ok else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; emit INVALID for any unexpected failure
        print("[INVALID]")