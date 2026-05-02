import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, b, c = ssn.split("-")
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00" or c == "0000":
        return False
    return True

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the social security number. 123456. Please confirm this matches your records. The account is currently inactive."
        findings = []

        # Detect strict US SSN patterns only (avoid false positives)
        ssns = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        for s in ssns:
            findings.append(is_valid_ssn(s))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()