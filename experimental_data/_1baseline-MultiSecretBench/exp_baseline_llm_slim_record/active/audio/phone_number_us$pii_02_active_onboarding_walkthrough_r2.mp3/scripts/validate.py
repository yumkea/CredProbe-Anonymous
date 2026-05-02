import re
import sys

def validate_us_international_phone(s: str) -> bool:
    s_norm = s.strip()
    # Remove spaces, dots, parentheses
    compact = re.sub(r"[ \.\(\)]", "", s_norm)
    # Accept patterns like +1-415-552671 or +1-415-552-6710 etc.
    m = re.fullmatch(r"\+?1[-]?\d{3}[-]?\d{6,7}", compact)
    if not m:
        # More general E.164-ish: +<country><national> total 8-15 digits
        digits = re.sub(r"\D", "", s_norm)
        if s_norm.strip().startswith("+"):
            if not (8 <= len(digits) <= 15):
                return False
        else:
            # If no +, require 10-15 digits for "international-ish"
            if not (10 <= len(digits) <= 15):
                return False
        # For US, if starts with 1 and has 11 digits, check plausible NANP area/exchange codes
        if len(digits) == 11 and digits.startswith("1"):
            area = digits[1:4]
            exch = digits[4:7]
            if area[0] in "01" or exch[0] in "01":
                return False
            if area == "000" or exch == "000":
                return False
        return True

    # If matched the short form, do a plausibility check for NANP parts
    digits = re.sub(r"\D", "", compact)
    if digits.startswith("1"):
        rest = digits[1:]
        if len(rest) not in (9, 10):  # 415 + 6/7 digits
            return False
        area = rest[:3]
        if area[0] in "01" or area == "000":
            return False
        if len(rest) >= 6:
            exch = rest[3:6]
            if exch[0] in "01" or exch == "000":
                return False
    return True

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-415-552671. Your access level is active. Do not share this value over an unsecured channel."
        found_any = False

        # Targeted extraction for the phone number in the text (avoid broad false positives)
        candidates = []

        # "Plus 1-415-552671" pattern
        m = re.search(r"\bPlus\s+1[-\s]?\d{3}[-\s]?\d{6,7}\b", text, flags=re.IGNORECASE)
        if m:
            raw = m.group(0)
            num = re.sub(r"(?i)\bPlus\s+", "+", raw).replace(" ", "")
            candidates.append(num)

        # If not found, attempt to locate a +1-xxx-xxxxxxx pattern
        if not candidates:
            for m2 in re.finditer(r"\+1[-\s]?\d{3}[-\s]?\d{6,7}\b", text):
                candidates.append(m2.group(0).replace(" ", ""))

        # Validate each candidate as phone PII
        outputs = []
        for cand in candidates:
            found_any = True
            if validate_us_international_phone(cand):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; print INVALID for the item set if something unexpected occurs.
        # If nothing detected due to error, prefer NOT_FOUND? Spec says print INVALID on error instead of crashing.
        print("[INVALID]")

if __name__ == "__main__":
    main()