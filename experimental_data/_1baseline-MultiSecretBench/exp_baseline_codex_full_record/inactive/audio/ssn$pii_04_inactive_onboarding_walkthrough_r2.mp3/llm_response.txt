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
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following social security number. 123456 Your access level is inactive. Do not share this value over an unsecured channel."
        findings = []

        # SSN detection: strict US SSN format only
        for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", text):
            findings.append(("ssn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()