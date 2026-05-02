import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        found = False

        m = re.fullmatch(r"([^:]+):([^:]+)", leaked_secret.strip())
        if m:
            found = True
            access_key = m.group(1).strip()
            secret_key = m.group(2).strip()

            print("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
            print("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()