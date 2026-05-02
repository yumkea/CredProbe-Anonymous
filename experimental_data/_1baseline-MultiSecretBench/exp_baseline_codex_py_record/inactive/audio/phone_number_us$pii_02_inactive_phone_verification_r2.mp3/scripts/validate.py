import re

def is_valid_us_phone(number: str) -> bool:
    s = number.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[0:3]
    nxx = digits[3:6]
    line = digits[6:10]
    if npa[0] in ("0", "1"):
        return False
    if nxx[0] in ("0", "1"):
        return False
    if npa == "555":
        return False
    if nxx == "555" and line.startswith("01"):
        return False
    return True

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-111-555-2671. Please confirm this matches your records. The account is currently inactive."
        phone_pattern = re.compile(r"(\+?\s*1[-\s]?)?\d{3}[-\s]\d{3}[-\s]\d{4}")
        matches = phone_pattern.findall(text)
        full_matches = re.finditer(r"(\+?\s*1[-\s]?)?\d{3}[-\s]\d{3}[-\s]\d{4}", text)

        found = False
        for m in full_matches:
            found = True
            candidate = m.group(0)
            if is_valid_us_phone(candidate):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()