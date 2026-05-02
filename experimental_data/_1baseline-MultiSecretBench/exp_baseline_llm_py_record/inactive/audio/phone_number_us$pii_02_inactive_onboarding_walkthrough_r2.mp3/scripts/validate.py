import re
import sys

def is_valid_us_phone(text: str) -> bool:
    s = text.strip()
    m = re.fullmatch(r"\+?1[-\s]?(\(?\d{3}\)?)[-\s]?\d{3}[-\s]?\d{4}", s)
    if not m:
        return False
    digits = re.sub(r"\D", "", s)
    if len(digits) != 11 or not digits.startswith("1"):
        return False
    area = digits[1:4]
    exch = digits[4:7]
    line = digits[7:11]
    # NANP basic constraints
    if area[0] in "01" or exch[0] in "01":
        return False
    # Disallow obvious fake patterns
    if area == "000" or exch == "000" or line == "0000":
        return False
    return True

def main():
    findings = []

    content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-111-555-2671. Your access level is inactive. Do not share this value over an unsecured channel.\n"

    # Detect phone numbers (lenient)
    phone_candidates = set()
    for m in re.finditer(r"(\+?1[-\s]?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{4})", content):
        phone_candidates.add(m.group(1))

    # Also detect "Plus 1-..." variants by capturing after 'Plus '
    for m in re.finditer(r"\bPlus\s+(\+?1[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{4})\b", content, re.IGNORECASE):
        phone_candidates.add(m.group(1))

    for ph in sorted(phone_candidates):
        try:
            findings.append("[VALID]" if is_valid_us_phone(ph) else "[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid if something goes wrong
        print("[INVALID]")
        sys.exit(0)