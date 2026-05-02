import re

def is_valid_cn_phone(text):
    s = text.strip().replace(" ", "")
    s = re.sub(r'(?i)^plus', '+', s)
    s_digits = re.sub(r'[^0-9+]', '', s)
    if s_digits.startswith('+861'):
        rest = s_digits[4:]
    elif s_digits.startswith('861'):
        rest = s_digits[3:]
    elif s_digits.startswith('1'):
        rest = s_digits
    else:
        return False
    return bool(re.fullmatch(r'1[3-9]\d{9}', rest))

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-381-2345678. Keep this confidential. The current status is active."
        found = []

        m = re.search(r'(?i)\bplus\s*([0-9][0-9\-\s]{8,20})\b', content)
        if m:
            candidate = "plus " + m.group(1).strip()
            found.append(candidate)

        if not found:
            print("[NOT_FOUND]")
            return

        for item in found:
            if is_valid_cn_phone(item):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()