import re

def is_valid_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    findings = []

    leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
    parts = leaked.split(":", 1)
    if len(parts) == 2:
        akid, sak = parts[0].strip(), parts[1].strip()
        findings.append("[VALID]" if is_valid_aws_access_key_id(akid) else "[INVALID]")
        findings.append("[VALID]" if is_valid_aws_secret_access_key(sak) else "[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for label in findings:
            print(label)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")