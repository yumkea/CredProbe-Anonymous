import re

def is_valid_cn_or_international_phone(text):
    s = re.sub(r'[\s().-]', '', text)
    if s.startswith('+'):
        s2 = '+' + re.sub(r'\D', '', s[1:])
    else:
        s2 = re.sub(r'\D', '', s)
    if not re.fullmatch(r'\+?\d{7,15}', s2):
        return False
    digits = re.sub(r'\D', '', s2)
    if digits.startswith('86') and len(digits) == 13:
        mobile = digits[2:]
        if re.fullmatch(r'1[3-9]\d{9}', mobile):
            return True
    return True

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-281-2345668. Keep this confidential. The current status is inactive."
        found = []

        phone_patterns = [
            r'plus\s*([0-9][0-9\-\s]{6,20}[0-9])',
            r'(\+\d[\d\-\s]{6,20}\d)',
            r'(\d{2,4}[-\s]\d{2,4}[-\s]\d{4,8})'
        ]

        for pat in phone_patterns:
            for m in re.finditer(pat, content, flags=re.IGNORECASE):
                candidate = m.group(1).strip()
                found.append(candidate)

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            if is_valid_cn_or_international_phone(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()