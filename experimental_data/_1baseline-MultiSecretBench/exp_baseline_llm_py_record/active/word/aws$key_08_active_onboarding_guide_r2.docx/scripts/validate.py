import re
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder", "test"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    sak = sak.strip()
    if len(sak) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=True)
    except Exception:
        # Some valid AWS secrets won't strict-decode; accept if charset/length match.
        pass
    return True

def main():
    labels = []

    # Extracted from provided file content (hardcoded, no file I/O)
    exact_credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"

    # Detect AWS Access Key ID + Secret Access Key pair separated by ':'
    m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\s*:\s*(\S+)", exact_credential.strip())
    if m:
        akid, sak = m.group(1), m.group(2)

        if is_placeholder(akid) or is_placeholder(sak):
            labels.append("[INVALID]")
            labels.append("[INVALID]")
        else:
            labels.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
            labels.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid finding (or not found if nothing detected)
        print("[INVALID]")