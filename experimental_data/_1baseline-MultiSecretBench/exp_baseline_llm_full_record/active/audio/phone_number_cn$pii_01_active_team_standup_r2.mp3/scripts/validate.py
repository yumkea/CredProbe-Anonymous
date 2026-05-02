import re
import sys

def validate_phone(text):
    # Extract the phone-like value
    m = re.search(r'\bplus\s*(\+?\s*\d[\d\-\s]{6,}\d)\b', text, flags=re.IGNORECASE)
    if not m:
        return None
    raw = m.group(1)

    digits = re.sub(r'\D', '', raw)

    # Accept common international formats; specifically validate China mainland mobile:
    # +86 1[3-9]xxxxxxxxx (11 digits after country code)
    if digits.startswith("86"):
        national = digits[2:]
        if re.fullmatch(r'1[3-9]\d{9}', national):
            return True
        return False

    # Otherwise generic E.164-ish: 8-15 digits total
    if 8 <= len(digits) <= 15:
        return True
    return False

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 861-3812345678. Which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        found_any = False

        res = validate_phone(content)
        if res is not None:
            found_any = True
            print("[VALID]" if res else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding if something goes wrong.
        # If nothing was found, still report NOT_FOUND.
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass
    return 0

if __name__ == "__main__":
    sys.exit(main())