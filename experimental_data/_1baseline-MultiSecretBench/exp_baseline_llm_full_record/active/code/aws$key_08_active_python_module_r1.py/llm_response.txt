import re

def is_placeholder(s: str) -> bool:
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourapikey",
        "todo", "tbd", "xxx", "example", "sample", "<placeholder>", "placeholder",
        "test", "dummy", "null", "none"
    ]
    return v in placeholders or any(p in v for p in ["<", ">", "your_", "replace_me"])

def valid_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def valid_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are typically 40 chars from [A-Za-z0-9/+=]
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak))

def main():
    findings = []

    leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
    parts = leaked_secret.split(":", 1)
    if len(parts) == 2:
        akid, sak = parts[0].strip(), parts[1].strip()
        if is_placeholder(akid) or is_placeholder(sak):
            findings.append(False)
        else:
            findings.append(valid_aws_access_key_id(akid))
            findings.append(valid_aws_secret_access_key(sak))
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
        # Must not crash; mark as INVALID per requirements
        print("[INVALID]")