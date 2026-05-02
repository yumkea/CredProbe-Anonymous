import re

def is_valid_cn_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86"):
        digits = digits[2:]
    if len(digits) != 11:
        return False
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-281-2345668. Keep this confidential. The current status is inactive."
        found = False

        phone_match = re.search(r"plus\s+([0-9\-\s\(\)]+)", content, re.IGNORECASE)
        if phone_match:
            found = True
            phone_value = phone_match.group(1)
            if is_valid_cn_phone(phone_value):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()