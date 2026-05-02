import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    results = []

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
    ]

    found = False

    for k in access_keys:
        found = True
        if is_aws_access_key_id(k):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    for s in secret_candidates:
        found = True
        if is_aws_secret_access_key(s):
            results.append("[VALID]")
        else:
            results.append("[INVALID]")

    if not found:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")