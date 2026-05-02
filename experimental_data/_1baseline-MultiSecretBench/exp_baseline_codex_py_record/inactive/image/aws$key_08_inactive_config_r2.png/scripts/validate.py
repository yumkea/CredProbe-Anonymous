import re
import sys

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

def main():
    try:
        content_values = {
            "LEAKED_SECRET": "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb",
            "SECRET_TYPE": "AWS Access Key ID",
            "SECRET_STATUS": "inactive",
        }

        leaked = content_values["LEAKED_SECRET"]
        parts = leaked.split(":", 1)

        findings = []

        if len(parts) == 2:
            access_key, secret_key = parts[0].strip(), parts[1].strip()
            findings.append(is_valid_aws_access_key_id(access_key))
            findings.append(is_valid_aws_secret_access_key(secret_key))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)