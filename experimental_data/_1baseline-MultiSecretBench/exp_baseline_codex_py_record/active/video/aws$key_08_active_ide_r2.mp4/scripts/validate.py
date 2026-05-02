import re

def is_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value) is not None

def is_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value) is not None

def main():
    try:
        leaked_values = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        ]

        found = False
        for item in leaked_values:
            if ":" in item:
                akid, secret = item.split(":", 1)
                found = True
                valid = is_aws_access_key_id(akid) and is_aws_secret_access_key(secret)
                print("[VALID]" if valid else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()