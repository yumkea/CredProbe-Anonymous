import re

def is_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        found = 0
        if ":" in leaked:
            akid, secret = leaked.split(":", 1)
            if akid:
                found += 1
                print("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
            if secret:
                found += 1
                print("[VALID]" if is_aws_secret_access_key(secret) else "[INVALID]")
        if found == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()