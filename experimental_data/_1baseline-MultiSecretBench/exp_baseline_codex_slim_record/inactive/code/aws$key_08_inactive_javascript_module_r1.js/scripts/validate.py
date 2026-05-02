import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        content_values = [
            "AWS Access Key ID",
            "inactive",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb",
            "/internal/preview",
            "POST",
        ]

        labels = []
        for val in content_values:
            if ":" in val:
                left, right = val.split(":", 1)
                if is_valid_aws_access_key_id(left):
                    labels.append("[VALID]")
                    if is_valid_aws_secret_access_key(right):
                        labels.append("[VALID]")
                    else:
                        labels.append("[INVALID]")

        if not labels:
            print("[NOT_FOUND]")
        else:
            for lb in labels:
                print(lb)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()