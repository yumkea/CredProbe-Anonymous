import re
import sys

def is_us_phone_valid(s: str) -> bool:
    # Extract digits
    digits = re.sub(r"\D", "", s)
    # Accept leading country code 1
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[0:3]
    exchange = digits[3:6]
    subscriber = digits[6:10]

    # NANP basic checks
    if area[0] in "01" or exchange[0] in "01":
        return False

    # Reject obvious fictional/placeholder ranges: 555-01xx, 555-0100 to 555-0199
    if exchange == "555" and subscriber.startswith("01"):
        return False

    return True

def main():
    try:
        content = ("Verification Officer. As part of our security check, I will read back the U.S. phone number. "
                   "Plus 1-415-5552671. Please confirm this matches your records. The account is currently active.")
        found_any = False

        # Detect phone numbers (lenient, but avoid over-reporting)
        phone_candidates = set(re.findall(r"(?:\+?\s*1[\s\-\.]?)?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}", content))
        for ph in phone_candidates:
            if re.search(r"\d", ph):
                found_any = True
                if is_us_phone_valid(ph):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID for this single check context
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)