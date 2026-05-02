import re

def is_valid_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)

    # China mainland mobile with country code 86 (allow separators in original text)
    # Expect 13 digits total when prefixed with 86: 86 + 1[3-9] + 9 digits
    if len(digits) == 13 and digits.startswith("86"):
        local = digits[2:]
        if re.fullmatch(r"1[3-9]\d{9}", local):
            return True

    # Also allow explicit +86 forms with separators
    if re.fullmatch(r"\+?86[-\s]?(1[3-9]\d{9})", s):
        return True

    return False

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 861-3812345678. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        found = []

        # Detect explicit "plus 861-3812345678" style from text
        m = re.search(r"\bplus\s+([0-9][0-9\-\s]{8,20})\b", content, re.IGNORECASE)
        if m:
            found.append(m.group(1).strip())

        # Additional generic international/China pattern scan
        for m2 in re.finditer(r"(\+?\d[\d\-\s]{8,20}\d)", content):
            candidate = m2.group(1).strip()
            if candidate not in found and ("86" in re.sub(r"\D", "", candidate)):
                found.append(candidate)

        validated_any = False
        for candidate in found:
            # Keep under-reporting preference: only validate if clearly China mobile-like
            if len(re.sub(r"\D", "", candidate)) >= 11:
                validated_any = True
                if is_valid_phone(candidate):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not validated_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()