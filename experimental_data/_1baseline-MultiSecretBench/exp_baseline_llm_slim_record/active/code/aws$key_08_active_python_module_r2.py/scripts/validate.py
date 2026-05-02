import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey", "your_token_here",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if v.startswith("example") or v.startswith("sample"):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    findings = []

    # Extracted from provided file content
    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key pattern
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked_secret.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)

        if is_placeholder(akid) or is_placeholder(sak):
            findings.append(False)
        else:
            akid_ok = validate_aws_access_key_id(akid)
            sak_ok = validate_aws_secret_access_key(sak)
            findings.append(bool(akid_ok and sak_ok))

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