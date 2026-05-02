import re

def is_valid_cn_or_international_phone(text):
    s = re.sub(r'[\s\-()]+', '', text)
    if s.startswith('plus'):
        s = '+' + s[4:]
    if s.startswith('00'):
        s = '+' + s[2:]
    if s.startswith('+'):
        digits = s[1:]
        if not digits.isdigit():
            return False
        if s.startswith('+86') and len(digits) == 13:
            cn_mobile = digits[2:]
            return re.fullmatch(r'1[3-9]\d{9}', cn_mobile) is not None
        return 8 <= len(digits) <= 15
    if s.isdigit() and len(s) == 11 and s.startswith('1'):
        return re.fullmatch(r'1[3-9]\d{9}', s) is not None
    return False

if __name__ == "__main__":
    try:
        found = []
        phone_literal = "plus 8613812345678"
        if is_valid_cn_or_international_phone(phone_literal):
            found.append("[VALID]")
        else:
            found.append("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
        else:
            for item in found:
                print(item)
    except Exception:
        print("[INVALID]")