import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        leaked_secret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"
        parts = leaked_secret.split(":")
        results = []

        if len(parts) == 2:
            access_key_id, secret_key = parts[0], parts[1]
            if is_valid_aws_access_key_id(access_key_id):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

            if is_valid_aws_secret_access_key(secret_key):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()