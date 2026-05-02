import re
import base64

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "example", "test", "<placeholder>", "placeholder", "xxxxx", "xxx"
    ]
    if s in placeholders:
        return True
    if re.fullmatch(r"x{3,}", s):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are 40 chars, usually base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak.strip()))

def main():
    findings = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key pair in the leaked_secret
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)

        # Validate AKID
        findings.append(("[AWS_ACCESS_KEY_ID]", validate_aws_access_key_id(akid) and not is_placeholder(akid)))

        # Validate SAK (format check only)
        findings.append(("[AWS_SECRET_ACCESS_KEY]", validate_aws_secret_access_key(sak) and not is_placeholder(sak)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for _, ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID per secret/PII is impossible here, so print one INVALID
        print("[INVALID]")