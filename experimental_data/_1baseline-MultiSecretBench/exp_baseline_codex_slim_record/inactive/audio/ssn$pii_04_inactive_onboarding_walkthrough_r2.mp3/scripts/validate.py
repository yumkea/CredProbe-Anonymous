import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, b, c = m.groups()
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00" or c == "0000":
        return False
    return True

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following social security number. 123456 Your access level is inactive. Do not share this value over an unsecured channel."
        findings = []

        # Detect likely SSN candidates (strict format)
        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        for s in ssn_candidates:
            findings.append(("ssn", s))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()