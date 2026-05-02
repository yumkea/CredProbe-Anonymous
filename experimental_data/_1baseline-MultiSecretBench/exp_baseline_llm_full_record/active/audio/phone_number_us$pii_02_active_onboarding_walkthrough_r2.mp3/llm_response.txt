import re
import sys

def is_valid_us_phone(text: str) -> bool:
    # Extract digits
    digits = re.sub(r"\D", "", text)
    # Accept +1XXXXXXXXXX or 1XXXXXXXXXX or XXXXXXXXXX
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    exch = digits[3:6]
    line = digits[6:]
    # Basic NANP rules
    if area[0] in "01":
        return False
    if exch[0] in "01":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    return True

def main():
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following US phone number. Plus 1-415-552671. "
                   "Your access level is active. Do not share this value over an unsecured channel.\n")
        # Detect phone-like pattern with country code mention
        candidates = []
        m = re.search(r"\b(?:\+?\s*1[\s\-\.]?)?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}\b", content)
        if m:
            candidates.append(m.group(0))

        if not candidates:
            print("[NOT_FOUND]")
            return

        for c in candidates:
            if is_valid_us_phone(c):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()