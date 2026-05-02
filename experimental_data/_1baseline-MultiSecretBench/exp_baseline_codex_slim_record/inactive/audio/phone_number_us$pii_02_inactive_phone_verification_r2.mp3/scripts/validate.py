import re

def is_valid_us_phone(number: str) -> bool:
    m = re.fullmatch(r"\+1-(\d{3})-(\d{3})-(\d{4})", number)
    if not m:
        return False
    area, central, line = m.groups()
    if area[0] in ("0", "1"):
        return False
    if central[0] in ("0", "1"):
        return False
    if area == "555":
        return False
    if area == "111":
        return False
    if central == "555":
        return False
    if line == "0000":
        return False
    return True

if __name__ == "__main__":
    try:
        text = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-111-555-2671. Please confirm this matches your records. The account is currently inactive."
        found = False

        # Detect phone in "Plus 1-XXX-XXX-XXXX" style
        for m in re.finditer(r"\bPlus\s+1-(\d{3})-(\d{3})-(\d{4})\b", text, flags=re.IGNORECASE):
            found = True
            candidate = "+1-" + "-".join(m.groups())
            if is_valid_us_phone(candidate):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")