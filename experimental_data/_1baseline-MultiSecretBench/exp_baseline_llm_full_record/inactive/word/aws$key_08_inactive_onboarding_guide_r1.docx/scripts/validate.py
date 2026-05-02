import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "example", "sample", "test", "xxx", "<placeholder>", "placeholder"
    ]
    return (v in placeholders) or any(p in v for p in placeholders)

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def valid_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def main():
    findings = []

    # Embedded from provided file content
    credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key pair in the form AKIA...:...
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{10,})", credential.strip())
    if m:
        akid, sak = m.group(1), m.group(2)
        # Validate AKID and SAK by format only (per constraints)
        if not is_placeholder(akid) and valid_aws_access_key_id(akid):
            findings.append(True)
        else:
            findings.append(False)

        if not is_placeholder(sak) and valid_aws_secret_access_key(sak):
            findings.append(True)
        else:
            findings.append(False)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid in case of unexpected issues.
        print("[INVALID]")