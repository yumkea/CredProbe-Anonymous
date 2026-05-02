import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        findings = []

        access_keys = [
            "AKIA6IPIPW7ODHGGKOWU",
            "AKIA6JPIPW7QDHGGKQWU",
            "AKIA6JPlPW7QDHGGKQWU",
        ]

        secret_candidates = [
            "188ld0sy64wfIW",
            "188Id0sy64wfIW",
            "188ld0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb",
            "188Id0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "188Id0sy64wflW",
            "ItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "ItFY/G+Vp8/dDJypKKMtbcY1Cb",
        ]

        for k in access_keys:
            findings.append("[VALID]" if is_valid_aws_access_key_id(k) else "[INVALID]")

        for s in secret_candidates:
            findings.append("[VALID]" if is_valid_aws_secret_access_key(s) else "[INVALID]")

        if not findings:
            print("[NOT_FOUND]")
        else:
            for x in findings:
                print(x)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()