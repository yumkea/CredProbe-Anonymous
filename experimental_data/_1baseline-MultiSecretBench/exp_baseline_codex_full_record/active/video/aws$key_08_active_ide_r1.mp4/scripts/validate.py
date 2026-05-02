import re

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def validate_pair(leaked_secret):
    if ":" not in leaked_secret:
        return "[INVALID]"
    akid, sk = leaked_secret.split(":", 1)
    if is_aws_access_key_id(akid) and is_aws_secret_access_key(sk):
        return "[VALID]"
    return "[INVALID]"

if __name__ == "__main__":
    findings = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMt bCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfLWItFY/G+Vp8/dDJypKKMtbcYC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbcY1Cb",
    ]
    if not findings:
        print("[NOT_FOUND]")
    else:
        for s in findings:
            try:
                print(validate_pair(s))
            except Exception:
                print("[INVALID]")