import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or "") is not None

def main():
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        parts = leaked.split(":", 1)
        if len(parts) != 2:
            print("[INVALID]")
            return
        access_key, secret_key = parts[0].strip(), parts[1].strip()

        found = False

        if access_key:
            found = True
            print("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")

        if secret_key:
            found = True
            print("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()