import re

def is_valid_us_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[:3]
    nxx = digits[3:6]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    return True

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 1-415-55552671. Keep this confidential. The current status is active."
        found = re.findall(r"(?:\+?\s*1[-\s]?)?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{4,5}", content)
        if not found:
            print("[NOT_FOUND]")
            return
        for candidate in found:
            if is_valid_us_phone(candidate):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()