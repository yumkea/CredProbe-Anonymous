import re

def is_aws_access_key_id(v):
    return re.fullmatch(r"AKIA[A-Z0-9]{16}", v) is not None

def is_aws_secret_access_key(v):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    findings = []

    pairs = [
        ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbcY1Cb"),
        ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbyC1Cb"),
        ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb"),
        ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"),
        ("AKIA6JPIPW7QDHGGKQWU", "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbyC1Cb"),
        ("AKIA6JPIPW7QDHGGKQWU", "188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb"),
    ]

    for akid, sak in pairs:
        if is_aws_access_key_id(akid) and is_aws_secret_access_key(sak):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for x in findings:
            print(x)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")