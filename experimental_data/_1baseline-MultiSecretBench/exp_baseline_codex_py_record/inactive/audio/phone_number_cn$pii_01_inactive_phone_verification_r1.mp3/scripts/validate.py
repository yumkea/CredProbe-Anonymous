import re

def is_valid_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    # Handle numbers with international prefix, including "plus"
    if s.lower().startswith("plus"):
        # likely intended as +<countrycode>...
        pass
    # China mobile: 1[3-9] + 9 digits (11 total), optionally with country code 86
    if digits.startswith("86") and len(digits) == 13:
        core = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", core))
    if len(digits) == 11:
        return bool(re.fullmatch(r"1[3-9]\d{9}", digits))
    # International generic E.164-like length check (7-15 digits) with optional +
    if s.startswith("+") or s.lower().startswith("plus"):
        return 7 <= len(digits) <= 15
    return False

def main():
    try:
        content = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 861 281 2345668. Is that correct?"
        found = False

        # Detect candidate phone-like phrases around "plus"/"+" patterns
        candidates = []
        for m in re.finditer(r"(?:\+|plus)\s*[\d\s\-()]{7,25}", content, flags=re.IGNORECASE):
            candidates.append(m.group(0))

        # Also catch plain international/china-like number groups if present
        for m in re.finditer(r"\b(?:86[\s\-]?)?1[3-9]\d[\d\s\-]{7,12}\b", content):
            candidates.append(m.group(0))

        # Deduplicate while preserving order
        seen = set()
        uniq = []
        for c in candidates:
            k = c.strip().lower()
            if k not in seen:
                seen.add(k)
                uniq.append(c)

        for c in uniq:
            found = True
            if is_valid_phone(c):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()