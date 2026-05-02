import re

def is_valid_cn_or_international_phone(text):
    s = re.sub(r'[\s\-()]+', '', text)
    if s.startswith('+'):
        digits = s[1:]
        if not digits.isdigit():
            return False
        if digits.startswith('86') and len(digits) == 13:
            mobile = digits[2:]
            return bool(re.fullmatch(r'1[3-9]\d{9}', mobile))
        return 8 <= len(digits) <= 15
    if s.isdigit():
        if len(s) == 11 and s.startswith('1'):
            return bool(re.fullmatch(r'1[3-9]\d{9}', s))
        return 8 <= len(s) <= 15
    return False

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 8612812345668. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        found = []

        m = re.search(r'\bplus\s+(\d{8,15})\b', content, re.IGNORECASE)
        if m:
            found.append('+' + m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for p in found:
            if is_valid_cn_or_international_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()