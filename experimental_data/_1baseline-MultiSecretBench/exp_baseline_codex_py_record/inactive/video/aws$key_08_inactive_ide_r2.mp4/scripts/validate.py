import re

def is_valid_aws_access_key_id(value: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", value) is not None

def is_valid_aws_secret_access_key(value: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", value) is not None

def main():
    try:
        found_labels = []

        leaked_values = [
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWXtFY/G+Vp8/dDJypKKMtbcYC1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMt bCY1Cb",
        ]

        seen = set()
        for item in leaked_values:
            if item in seen:
                continue
            seen.add(item)
            if ":" in item:
                access_key, secret_key = item.split(":", 1)
                access_ok = is_valid_aws_access_key_id(access_key)
                secret_ok = is_valid_aws_secret_access_key(secret_key)
                found_labels.append("[VALID]" if (access_ok and secret_ok) else "[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for label in found_labels:
                print(label)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()