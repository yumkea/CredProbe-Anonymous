import re

def is_us_phone_valid(text):
    patterns = [
        r'Plus\s*1[-\s]?\d{3}[-\s]?\d{6,7}\b',
        r'\+1[-\s]?\d{3}[-\s]?\d{6,7}\b',
        r'\b1[-\s]?\d{3}[-\s]?\d{6,7}\b'
    ]
    for p in patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            s = m.group(0)
            digits = re.sub(r'\D', '', s)
            if digits.startswith('1'):
                digits = digits[1:]
            if len(digits) == 10:
                return True
            return False
    return None

def main():
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-415-552671. Your access level is active. Do not share this value over an unsecured channel."
        found_any = False

        phone_result = is_us_phone_valid(content)
        if phone_result is not None:
            found_any = True
            print("[VALID]" if phone_result else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()