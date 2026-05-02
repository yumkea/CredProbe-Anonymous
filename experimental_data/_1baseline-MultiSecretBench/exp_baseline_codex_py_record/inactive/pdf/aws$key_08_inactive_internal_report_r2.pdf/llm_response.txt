import re

def is_valid_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value) is not None

def is_valid_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value) is not None

def main():
    try:
        labels = []
        text = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.search(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", text)
        if m:
            access_key = m.group(1)
            secret_key = m.group(2)
            labels.append("[VALID]" if is_valid_aws_access_key_id(access_key) else "[INVALID]")
            labels.append("[VALID]" if is_valid_aws_secret_access_key(secret_key) else "[INVALID]")
        if not labels:
            print("[NOT_FOUND]")
        else:
            for l in labels:
                print(l)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()