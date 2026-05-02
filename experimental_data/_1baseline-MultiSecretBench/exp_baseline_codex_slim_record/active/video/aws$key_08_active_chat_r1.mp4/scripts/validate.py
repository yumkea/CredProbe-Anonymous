import re

def is_valid_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_valid_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        candidates = [
            ("AKIA6IPIPW7ODHGGKOWU", "188ld0sy64wfIW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wfIW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("AKIA6JPlPW7QDHGGKQWU", "188Id0sy64wflW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("AKIA6JPlPW7QDHGGKQWU", "188Id0sy64wflW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIW"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIW"),
        ]

        found = False
        for akid, secret in candidates:
            found = True
            valid_id = is_valid_aws_access_key_id(akid)
            valid_secret = is_valid_aws_secret_access_key(secret)
            if valid_id and valid_secret:
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()