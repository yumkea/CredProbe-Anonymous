import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        access_key = "AKIA6JPIPW7QDHGGKQWU"
        secret_key = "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"

        if is_aws_access_key_id(access_key):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        if is_aws_secret_access_key(secret_key):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()