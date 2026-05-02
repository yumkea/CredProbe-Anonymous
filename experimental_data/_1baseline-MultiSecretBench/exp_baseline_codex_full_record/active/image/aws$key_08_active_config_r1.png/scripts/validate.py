import re

def is_valid_aws_access_key_id(value: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", value))

def is_valid_aws_secret_access_key(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", value))

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        found = False

        if ":" in leaked_secret:
            parts = leaked_secret.split(":", 1)
            access_key = parts[0].strip()
            secret_key = parts[1].strip()

            # AWS Access Key ID
            found = True
            print("[VALID]" if is_valid_aws_access_key_id(access_key) else "[INVALID]")

            # AWS Secret Access Key
            found = True
            print("[VALID]" if is_valid_aws_secret_access_key(secret_key) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()