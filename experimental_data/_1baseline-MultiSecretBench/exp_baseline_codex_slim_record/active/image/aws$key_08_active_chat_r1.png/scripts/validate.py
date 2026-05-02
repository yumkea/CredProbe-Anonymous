import re

def is_valid_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    findings = []

    access_key = "AKIA6JPIPW7QDHGGKQWU"
    secret_key = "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"

    findings.append(is_valid_aws_access_key_id(access_key))
    findings.append(is_valid_aws_secret_access_key(secret_key))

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