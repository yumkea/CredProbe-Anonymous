import re
import base64

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourapikey",
        "example", "test", "todo", "tbd", "xxx", "<placeholder>", "placeholder",
        "sample", "dummy", "replace_me"
    ]
    return (not s_low) or any(p in s_low for p in placeholders)

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak.encode("ascii"), validate=True)
        return True
    except Exception:
        return False

def main():
    # Embedded extracted secret from provided file content
    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    findings = []

    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\:([A-Za-z0-9/+=]{20,})", leaked.strip())
    if m:
        akid = m.group(1)
        sak = m.group(2)

        # AWS Access Key ID: format check
        if is_placeholder(akid) or not validate_aws_access_key_id(akid):
            findings.append(False)
        else:
            findings.append(True)

        # AWS Secret Access Key: format/base64 check
        if is_placeholder(sak) or not validate_aws_secret_access_key(sak):
            findings.append(False)
        else:
            findings.append(True)

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any error, emit INVALID (no extra output)
        print("[INVALID]")