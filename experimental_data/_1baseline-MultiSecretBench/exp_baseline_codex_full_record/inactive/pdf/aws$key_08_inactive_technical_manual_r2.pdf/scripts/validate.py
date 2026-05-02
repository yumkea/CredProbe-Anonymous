import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        findings = []

        access_key_id = "AKIA6JPIPW7QDHGGKQWU"
        secret_key = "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"

        # Validate extracted credential pair from embedded text
        findings.append("[VALID]" if is_aws_access_key_id(access_key_id) else "[INVALID]")
        findings.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()