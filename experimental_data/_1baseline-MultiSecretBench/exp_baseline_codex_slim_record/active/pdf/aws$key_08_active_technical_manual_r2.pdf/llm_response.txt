import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    results = []
    try:
        credential = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", credential)
        if m:
            akid, secret = m.group(1), m.group(2)
            if is_aws_access_key_id(akid) and is_aws_secret_access_key(secret):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        else:
            results.append("[INVALID]")
    except Exception:
        results.append("[INVALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")