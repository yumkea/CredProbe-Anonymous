import re
import sys

def validate_phone(text):
    # Extract the phone number as it appears
    m = re.search(r'\bplus\s*([0-9][0-9\-\s]{6,}[0-9])\b', text, flags=re.IGNORECASE)
    if not m:
        return None, False
    raw = m.group(1)

    # Normalize to digits with optional leading +
    digits = re.sub(r'\D', '', raw)
    if not digits:
        return raw, False

    # Validate: E.164-like with country code 86 + 11 digits (China mainland mobile)
    # Here the number given is "861-281-2345668" -> digits "8612812345668"
    # After country code 86, remaining should be 11 digits for mainland mobile.
    if digits.startswith("86") and len(digits) == 13:
        mobile = digits[2:]
        # Mainland mobile: starts with 1 and second digit 3-9
        if re.fullmatch(r'1[3-9]\d{9}', mobile):
            return raw, True
        else:
            return raw, False

    # Otherwise accept generic international phone: 7-15 digits total
    if 7 <= len(digits) <= 15:
        return raw, True

    return raw, False

def main():
    try:
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The China phone number assigned to your account is plus 861-281-2345668. "
                   "Keep this confidential. The current status is inactive.\n")

        found_any = False
        phone_raw, ok = validate_phone(content)
        if phone_raw is not None:
            found_any = True
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        # Must not crash; print INVALID for any unexpected errors.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()