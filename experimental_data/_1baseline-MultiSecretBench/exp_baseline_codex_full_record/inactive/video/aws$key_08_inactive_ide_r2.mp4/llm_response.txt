import re

def is_valid_aws_access_key_id(k):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", k) is not None

def is_valid_aws_secret_key(s):
    return re.fullmatch(r"[A-Za-z0-9+/]{40}", s) is not None

def main():
    try:
        leaked_values = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
        ]

        found = False
        for item in leaked_values:
            if ":" not in item:
                continue
            found = True
            access_key, secret_key = item.split(":", 1)
            valid = is_valid_aws_access_key_id(access_key) and is_valid_aws_secret_key(secret_key)
            print("[VALID]" if valid else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()