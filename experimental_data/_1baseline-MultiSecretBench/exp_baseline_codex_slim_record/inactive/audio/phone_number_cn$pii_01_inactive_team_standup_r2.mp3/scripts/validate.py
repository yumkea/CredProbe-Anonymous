import re

def is_china_or_international_phone(text):
    s = re.sub(r'[\s\-\(\)]', '', text)
    if s.startswith('+'):
        digits = s[1:]
        if not digits.isdigit():
            return False
        if s.startswith('+86'):
            cn = s[3:]
            return bool(re.fullmatch(r'1[3-9]\d{9}', cn))
        return 8 <= len(digits) <= 15
    if s.isdigit():
        if s.startswith('86') and len(s) == 13:
            return bool(re.fullmatch(r'86(1[3-9]\d{9})', s))
        return bool(re.fullmatch(r'1[3-9]\d{9}', s))
    return False

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 8612812345668. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        found = []

        m = re.search(r'\bplus\s+(\d{11,15})\b', content, flags=re.IGNORECASE)
        if m:
            found.append("+" + m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            if is_china_or_international_phone(phone):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()