import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def main():
    try:
        text = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6IPIPW7ODHGGKOWU:188ld0sy64wfIW
AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW
AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW
AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb
AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb
AKIA6JPlPW7QDHGGKQWU:188Id0sy64wfIWXtFY/G+Vp8/dDjypKKMtbCY1Cb
AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb
AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb
AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDJypKKMt bCY1Cb
"""
        candidates = set(re.findall(r"\bAKIA[0-9A-Za-z]{16}\b", text))
        if not candidates:
            print("[NOT_FOUND]")
            return
        for c in sorted(candidates):
            if is_aws_access_key_id(c):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()