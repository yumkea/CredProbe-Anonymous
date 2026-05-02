import re
import sys

def is_valid_ssn_like(text: str) -> bool:
    # US SSN requires XXX-XX-XXXX (or sometimes XXX XX XXXX). Provided value is 6 digits, invalid.
    m = re.fullmatch(r"(\d{3})[- ]?(\d{2})[- ]?(\d{4})", text.strip())
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or g == "00" or s == "0000":
        return False
    if a == "666" or (900 <= int(a) <= 999):
        return False
    return True

def main():
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following social security number. 123456 Your access level is inactive. "
                   "Do not share this value over an unsecured channel.\n")
        findings = []

        # SSN detection (strict format); do not over-report random numbers
        for m in re.finditer(r"\b\d{3}[- ]\d{2}[- ]\d{4}\b", content):
            findings.append(("ssn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "ssn":
                print("[VALID]" if is_valid_ssn_like(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()