import re

def is_valid_e164_phone(s: str) -> bool:
    # Accept formats like "+11115552671" or "plus 11115552671" (normalize to +)
    s = s.strip()
    if s.lower().startswith("plus "):
        s = "+" + s[5:].strip()
    s = re.sub(r"[()\s\-\.]", "", s)
    if not s.startswith("+"):
        return False
    digits = s[1:]
    if not digits.isdigit():
        return False
    if not (8 <= len(digits) <= 15):
        return False
    # Avoid obviously fake sequences (all same digit)
    if len(set(digits)) == 1:
        return False
    return True

def main():
    text = "Yesterday I validated the US phone number for staging. The value is plus 11115552671, which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
    found = []

    try:
        # Detect explicit "plus <digits>" phone
        m = re.search(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE)
        if m:
            found.append("plus " + m.group(1))

        # Detect generic E.164-like phones with +
        for m2 in re.finditer(r"(?<!\w)\+\d{8,15}(?!\w)", text):
            found.append(m2.group(0))

        # Deduplicate
        found_unique = []
        seen = set()
        for v in found:
            if v not in seen:
                seen.add(v)
                found_unique.append(v)

        if not found_unique:
            print("[NOT_FOUND]")
            return

        for phone in found_unique:
            try:
                if is_valid_e164_phone(phone):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # If something goes wrong in detection, do not crash
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()