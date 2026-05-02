import re, base64, json

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here",
    "todo", "tbd", "<placeholder>", "placeholder", "example", "test", "dummy", "sample",
    "replace_me", "replace-me", "insert_here", "insert-here"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if "your" in v and "key" in v and "here" in v:
        return True
    if v.startswith("<") and v.endswith(">"):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or ""))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access key is 40 chars, typically base64-like charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak or ""))

def main():
    try:
        findings = []

        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        if leaked_secret and ":" in leaked_secret:
            akid, sak = leaked_secret.split(":", 1)
            akid = akid.strip()
            sak = sak.strip()

            # Validate Access Key ID (format)
            if is_placeholder(akid):
                findings.append(False)
            else:
                findings.append(validate_aws_access_key_id(akid))

            # Validate Secret Access Key (format)
            if is_placeholder(sak):
                findings.append(False)
            else:
                findings.append(validate_aws_secret_access_key(sak))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()