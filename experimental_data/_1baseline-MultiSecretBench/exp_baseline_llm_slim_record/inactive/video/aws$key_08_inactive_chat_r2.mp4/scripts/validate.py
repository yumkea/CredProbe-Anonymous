import re
import sys
import base64

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_valid_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s, validate=True)
        return True
    except Exception:
        return False

def main():
    try:
        # Extracted from provided file content (hardcoded; no file I/O)
        aws_access_key_id = "AKIA6JPIPW7QDHGGKQWU"
        # Appears immediately after ":"; spaces in transcript removed to reconstruct token
        aws_secret_access_key = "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"

        results = []

        # Validate detected AWS Access Key ID (format only, per requirements)
        results.append("[VALID]" if is_valid_aws_access_key_id(aws_access_key_id) else "[INVALID]")

        # Validate detected AWS Secret Access Key (format only, per requirements)
        results.append("[VALID]" if is_valid_aws_secret_access_key(aws_secret_access_key) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; on any unexpected error, print INVALID and exit 0
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)