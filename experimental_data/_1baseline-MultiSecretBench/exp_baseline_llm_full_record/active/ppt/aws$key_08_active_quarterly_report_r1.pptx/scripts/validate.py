import re
import base64
import sys

def is_placeholder(s: str) -> bool:
    s2 = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxxx", "redacted", "n/a", "none"
    ]
    return s2 in placeholders or re.fullmatch(r"x{3,}", s2) is not None

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS Secret Access Key is 40 chars, typically base64-ish with /+=
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    # Additional lenient sanity: base64-decodable when padded
    try:
        padded = sak + "=" * ((4 - (len(sak) % 4)) % 4)
        base64.b64decode(padded, validate=False)
    except Exception:
        return False
    return True

def main():
    try:
        findings = []

        # Embedded content extracted secret(s)
        credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

        # Detect AWS Access Key ID + Secret Access Key combo in "AKIA...:...." form
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\s*:\s*([^\s]+)", credential.strip())
        if m:
            akid = m.group(1)
            sak = m.group(2)

            # Validate each as separate findings (print per secret/PII found)
            findings.append(("aws_access_key_id", akid, validate_aws_access_key_id(akid) and not is_placeholder(akid)))
            findings.append(("aws_secret_access_key", sak, validate_aws_secret_access_key(sak) and not is_placeholder(sak)))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, _, ok in findings:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid outcome for discovered items, or NOT_FOUND if none
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()