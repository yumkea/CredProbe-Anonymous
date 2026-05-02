import re

def is_valid_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_valid_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        findings = []

        if ":" in leaked_secret:
            parts = leaked_secret.split(":")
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
    main()