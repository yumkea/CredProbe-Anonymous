import re

def is_aws_access_key_id(s: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        found = False

        if ":" in leaked_secret:
            parts = leaked_secret.split(":")
            if len(parts) == 2:
                akid, sak = parts[0].strip(), parts[1].strip()
                if akid or sak:
                    found = True
                    if is_aws_access_key_id(akid) and is_aws_secret_access_key(sak):
                        print("[VALID]")
                    else:
                        print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()