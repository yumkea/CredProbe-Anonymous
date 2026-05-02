import re

def is_valid_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86") and len(digits) == 13:
        local = digits[2:]
    elif len(digits) == 11:
        local = digits
    else:
        return False
    return re.fullmatch(r"1[3-9]\d{9}", local) is not None

if __name__ == "__main__":
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-381-2345678. Keep this confidential. The current status is active."
        found = []

        m = re.search(r"plus\s+([0-9\-\s\(\)]+)", content, flags=re.IGNORECASE)
        if m:
            candidate = m.group(1).strip().rstrip(".")
            found.append(candidate)

        if not found:
            print("[NOT_FOUND]")
        else:
            for v in found:
                if is_valid_phone(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")