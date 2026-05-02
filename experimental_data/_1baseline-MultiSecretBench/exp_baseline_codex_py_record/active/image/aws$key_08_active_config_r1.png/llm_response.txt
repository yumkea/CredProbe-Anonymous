import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    outputs = []
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        if ":" in leaked_secret:
            access_key, secret_key = leaked_secret.split(":", 1)
            outputs.append("[VALID]" if is_aws_access_key_id(access_key) else "[INVALID]")
            outputs.append("[VALID]" if is_aws_secret_access_key(secret_key) else "[INVALID]")
        else:
            outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")