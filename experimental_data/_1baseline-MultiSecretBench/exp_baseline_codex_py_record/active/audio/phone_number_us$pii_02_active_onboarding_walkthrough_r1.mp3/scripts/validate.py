import re

def is_valid_us_intl_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1") and len(digits) == 12:
        digits = digits[1:]
    if len(digits) != 11:
        return False
    if not digits.startswith("1"):
        return False
    if not re.match(r"^\+?1[-\s]?\d{3}[-\s]?\d{7,8}$", s):
        return False
    return True

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 1-415-55552671. Keep this confidential. The current status is active."
        findings = []

        m = re.search(r"(?:plus\s*)?(\+?1[-\s]?\d{3}[-\s]?\d{7,8})", content, re.IGNORECASE)
        if m:
            phone = m.group(1)
            findings.append(("phone", phone))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "phone":
                print("[VALID]" if is_valid_us_intl_phone(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()