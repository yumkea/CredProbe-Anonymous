import re

def is_valid_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value or "") is not None

def is_valid_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value or "") is not None

def main():
    outputs = []
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]+)", leaked_secret)
        if m:
            access_key = m.group(1)
            secret_key = m.group(2)
            outputs.append("[VALID]" if is_valid_aws_access_key_id(access_key) else "[INVALID]")
            outputs.append("[VALID]" if is_valid_aws_secret_access_key(secret_key) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")