import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        access_key_id = "AKIA6JPIPW7QDHGGKQWU"
        secret_access_key = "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"

        found = 0

        if access_key_id:
            found += 1
            print("[VALID]" if is_aws_access_key_id(access_key_id) else "[INVALID]")

        if secret_access_key:
            found += 1
            print("[VALID]" if is_aws_secret_access_key(secret_access_key) else "[INVALID]")

        if found == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()