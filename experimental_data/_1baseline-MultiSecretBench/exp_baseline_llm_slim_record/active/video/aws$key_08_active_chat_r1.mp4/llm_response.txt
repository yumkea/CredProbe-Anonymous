import re
import base64

def is_valid_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s.strip()))

def is_valid_aws_secret_access_key(s: str) -> bool:
    s = s.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    findings = []

    # Hardcoded values extracted from provided file content (unique best candidates)
    aws_access_key_ids = [
        "AKIA6IPIPW7ODHGGKOWU",
        "AKIA6JPIPW7QDHGGKQWU",
    ]

    # Candidate secrets observed appended/adjacent in text; validate by format only
    aws_secret_candidates = [
        "188ld0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb",
        "188Id0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb",
        "188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb",
        "188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb",
        "188Id0sy64wflW",
        "188ld0sy64wfIW",
        "ItFY/G+Vp8/dDjypKKMtbCY1Cb",
        "ItFY/G+Vp8/dDJypKKMtbCY1Cb",
        "ItFY/G+Vp8/dDJypKKMtbcY1Cb",
    ]

    for akid in aws_access_key_ids:
        findings.append("[VALID]" if is_valid_aws_access_key_id(akid) else "[INVALID]")

    for sak in aws_secret_candidates:
        findings.append("[VALID]" if is_valid_aws_secret_access_key(sak) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
        return

    for line in findings:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")