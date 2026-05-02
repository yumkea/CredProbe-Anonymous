import re

def is_valid_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    try:
        candidates = [
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbcY1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbyC1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbyC1Cb"),
            ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb"),
        ]

        seen = set()
        found = False
        for akid, sak in candidates:
            key = (akid, sak)
            if key in seen:
                continue
            seen.add(key)
            found = True
            if is_valid_aws_access_key_id(akid) and is_valid_aws_secret_access_key(sak):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()