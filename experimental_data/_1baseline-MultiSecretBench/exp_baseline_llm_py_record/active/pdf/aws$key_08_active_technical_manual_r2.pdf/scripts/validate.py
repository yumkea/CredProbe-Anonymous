import re, sys, base64

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    if t in placeholders:
        return True
    if re.fullmatch(r"x{3,}", t or ""):
        return True
    return False

def validate_aws_access_key_id(key: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", key.strip()))

def validate_aws_secret_access_key(sk: str) -> bool:
    s = sk.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
    except Exception:
        return False
    return True

def main():
    found = 0
    labels = []

    try:
        # Extracted from provided file content
        combo = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb".strip()

        # Detect AWS Access Key ID + Secret Access Key in "AKIA...:...." form
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16})\s*:\s*([A-Za-z0-9/+=]{20,80})", combo)
        if m:
            akid = m.group(1)
            secret = m.group(2)

            # Validate AKID (format check)
            found += 1
            if is_placeholder(akid):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")

            # Validate Secret Access Key (format check)
            found += 1
            if is_placeholder(secret):
                labels.append("[INVALID]")
            else:
                labels.append("[VALID]" if validate_aws_secret_access_key(secret) else "[INVALID]")
    except Exception:
        # Must not crash; count as an invalid validation result if something was detected
        if found == 0:
            print("[NOT_FOUND]")
            return
        labels.append("[INVALID]")

    if found == 0:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            sys.stdout.write(lab + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Always exit 0; do not print [ERROR]
        print("[INVALID]")