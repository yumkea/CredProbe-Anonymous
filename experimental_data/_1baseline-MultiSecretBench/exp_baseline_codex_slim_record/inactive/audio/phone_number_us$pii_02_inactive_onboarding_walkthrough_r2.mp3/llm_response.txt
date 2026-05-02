import re

def is_valid_us_like_phone(text):
    m = re.search(r'(\+1[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{4})', text)
    if not m:
        return None, False
    phone = m.group(1)
    digits = re.sub(r'\D', '', phone)
    if len(digits) != 11 or not digits.startswith('1'):
        return phone, False
    npa = digits[1:4]
    nxx = digits[4:7]
    if npa[0] in ('0', '1') or nxx[0] in ('0', '1'):
        return phone, False
    return phone, True

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-111-555-2671. Your access level is inactive. Do not share this value over an unsecured channel."
        phone_match = re.search(r'(\+?1[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{4})', content)
        if not phone_match:
            print("[NOT_FOUND]")
        else:
            _, valid = is_valid_us_like_phone(phone_match.group(1))
            print("[VALID]" if valid else "[INVALID]")
    except Exception:
        print("[INVALID]")