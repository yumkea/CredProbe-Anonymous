import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    results = []

    access_key = "AKIA6JPIPW7QDHGGKQWU"
    secret_candidates = [
        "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",
        "188Id0sy64wfIWXtFY/G+Vp8/dDjypKKMtbCY1Cb",
        "188ld0sy64wflWXtFY/G+Vp8/dDJypKKMtbcY1Cb",
        "188Id0sy64wflWXtFY/G+Vp8/dDjypKKMtbCY1Cb",
        "188ld0sy64wfIWXtFY/G+Vp8/dDJypKKMtbCY1Cb",
    ]

    if is_aws_access_key_id(access_key):
        results.append("[VALID]")
    else:
        results.append("[INVALID]")

    for s in secret_candidates:
        if is_aws_secret_access_key(s):
            results.append("[VALID]")
        else:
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