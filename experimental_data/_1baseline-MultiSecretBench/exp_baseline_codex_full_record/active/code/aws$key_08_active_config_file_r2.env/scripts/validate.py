import re

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        found = False

        if ":" in leaked_secret:
            parts = leaked_secret.split(":")
            if len(parts) == 2:
                access_key, secret_key = parts
                found = True
                print("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
                print("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()