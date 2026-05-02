import re

def is_valid_cn_or_intl_phone(text):
    s = re.sub(r'[\s\-\(\)]', '', text)
    s = s.replace('plus', '+').replace('PLUS', '+')
    s = re.sub(r'(?i)\bplus\b', '+', s)
    m = re.search(r'(\+?\d{7,15})', s)
    if not m:
        return False
    num = m.group(1)
    digits = re.sub(r'\D', '', num)
    if num.startswith('+86') and len(digits) in (13, 14):
        return True
    if num.startswith('+') and 8 <= len(digits) <= 15:
        return True
    if re.fullmatch(r'1[3-9]\d{9}', digits):
        return True
    return False

def main():
    try:
        content = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 861 281 2345668. Is that correct?"
        found = []

        phone_pattern = re.compile(r'(?i)(?:\bplus\b|\+)\s*\d(?:[\d\s\-\(\)]{5,}\d)')
        for match in phone_pattern.finditer(content):
            found.append(("phone", match.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "phone":
                print("[VALID]" if is_valid_cn_or_intl_phone(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()