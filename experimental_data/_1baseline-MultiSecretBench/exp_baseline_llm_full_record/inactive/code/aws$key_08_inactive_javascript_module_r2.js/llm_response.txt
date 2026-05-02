import re
import base64
import sys

PLACEHOLDERS = {
    "xxx", "xxxx", "your_key_here", "your-api-key", "your_api_key", "changeme", "change_me",
    "todo", "tbd", "placeholder", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
}

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'").strip()
    if not v:
        return True
    lv = v.lower()
    if lv in PLACEHOLDERS:
        return True
    if "your_" in lv or "your-" in lv or "changeme" in lv or "placeholder" in lv:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    v = sak.strip()
    if len(v) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v))

def main():
    findings = []

    # Extracted from provided file content
    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

    try:
        if leaked_secret and ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            # AWS keys: format validation only (per requirements)
            if validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak) and not is_placeholder(akid) and not is_placeholder(sak):
                findings.append(True)
            else:
                findings.append(False)
    except Exception:
        findings.append(False)

    if not findings:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in findings:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        sys.stdout.write("[INVALID]\n")