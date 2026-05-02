import re

def is_valid_cn_or_intl_phone(text):
    s = re.sub(r'[\s\-().]', '', text)
    if s.lower().startswith('plus'):
        s = '+' + s[4:]
    m = re.search(r'\+?\d{10,15}', s)
    if not m:
        return None
    num = m.group(0)
    digits = num[1:] if num.startswith('+') else num

    if digits.startswith('86') and len(digits) == 13:
        cn_mobile = digits[2:]
        if re.fullmatch(r'1[3-9]\d{9}', cn_mobile):
            return True
        return False

    if num.startswith('+'):
        return bool(re.fullmatch(r'\+\d{10,15}', num))
    return bool(re.fullmatch(r'\d{10,15}', num))

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 8612812345668. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        found_any = False

        phone_match = re.search(r'(plus\s*\d{10,15}|\+?\d{10,15})', content, re.IGNORECASE)
        if phone_match:
            found_any = True
            valid = is_valid_cn_or_intl_phone(phone_match.group(0))
            if valid:
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()