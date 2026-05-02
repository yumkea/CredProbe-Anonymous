import re
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = {
        "xxx", "changeme", "todo", "example", "test", "your_key_here",
        "<placeholder>", "<authentication-token>", "<secret engine>",
        "<path to secret>", "<key>", "<is base64 encoded?>"
    }
    return s in placeholders or s.startswith("<") and s.endswith(">")

def validate_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def validate_aws_secret_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def validate_generic_secret(v: str) -> bool:
    if not v or is_placeholder(v):
        return False
    return len(v.strip()) >= 8

def main():
    findings = []

    access_key_id = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    secret_access_key = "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"
    tfc_token = "<authentication-token>"

    if access_key_id:
        findings.append(validate_aws_access_key_id(access_key_id))
    if secret_access_key:
        findings.append(validate_aws_secret_key(secret_access_key))
    if tfc_token:
        findings.append(validate_generic_secret(tfc_token))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")