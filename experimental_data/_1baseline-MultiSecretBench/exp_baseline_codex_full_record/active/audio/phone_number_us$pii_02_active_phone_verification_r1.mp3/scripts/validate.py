import re

def is_valid_us_phone(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[:3]
    nxx = digits[3:6]
    # NANP basic validity: area code and central office code cannot start with 0 or 1
    if npa[0] in "01" or nxx[0] in "01":
        return False
    return True

def main():
    try:
        content = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 1 4 1 5 5 5 5 5 2 6 7 1. Is that correct?"
        found = []

        # Detect spoken-format international/US phone in text
        spoken_match = re.search(r"plus\s+((?:\d\s*){11,15})", content, flags=re.IGNORECASE)
        if spoken_match:
            spoken_digits = re.sub(r"\D", "", spoken_match.group(1))
            found.append(spoken_digits)

        # Also detect standard phone-like patterns just in case
        for m in re.finditer(r"(?:\+?1[\s\-\.]?)?(?:\(?\d{3}\)?[\s\-\.]?)\d{3}[\s\-\.]?\d{4}", content):
            found.append(m.group(0))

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