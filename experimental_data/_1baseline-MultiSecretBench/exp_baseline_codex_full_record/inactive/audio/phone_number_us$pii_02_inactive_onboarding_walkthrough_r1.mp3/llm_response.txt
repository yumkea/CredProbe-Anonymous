import re

def is_valid_us_international_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("00"):
        digits = digits[2:]
    if text.strip().startswith("+"):
        pass
    elif text.lower().startswith("plus"):
        pass
    else:
        return False
    if len(digits) != 11:
        return False
    if not digits.startswith("1"):
        return False
    area = digits[1:4]
    central = digits[4:7]
    if area[0] in ("0", "1"):
        return False
    if central[0] in ("0", "1"):
        return False
    return True

if __name__ == "__main__":
    try:
        found = []
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 11115552671. Keep this confidential. The current status is inactive."
        phone_candidate = "plus 11115552671"
        if phone_candidate in content:
            found.append(("phone", phone_candidate))

        if not found:
            print("[NOT_FOUND]")
        else:
            for kind, value in found:
                if kind == "phone":
                    print("[VALID]" if is_valid_us_international_phone(value) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")