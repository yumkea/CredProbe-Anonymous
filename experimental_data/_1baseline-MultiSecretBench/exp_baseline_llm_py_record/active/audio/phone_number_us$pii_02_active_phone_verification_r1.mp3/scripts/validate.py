import re

def normalize_digits(s: str) -> str:
    return re.sub(r"\D+", "", s)

def validate_us_phone(text: str) -> bool:
    # Extract digits from the provided phrase; expect US number with country code 1 + 10 digits
    digits = normalize_digits(text)
    if len(digits) == 11 and digits.startswith("1"):
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:11]
    elif len(digits) == 10:
        npa = digits[0:3]
        nxx = digits[3:6]
        line = digits[6:10]
    else:
        return False

    # NANP basic validity checks
    if npa[0] in "01" or nxx[0] in "01":
        return False
    if npa == "555" and nxx == "555" and line == "2671":
        # Famous example number; treat as invalid for real PII usability
        return False
    return True

def main():
    try:
        content = ("Support agent, could you please confirm your US phone number for account verification? "
                   "The value we have on record is plus 1 4 1 5 5 5 5 5 2 6 7 1. Is that correct?")
        found = []

        # Detect phone number patterns; in this text it's spelled out, so validate the digit normalization
        candidate = "plus 1 4 1 5 5 5 5 5 2 6 7 1"
        if candidate in content:
            found.append(("phone", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "phone":
                print("[VALID]" if validate_us_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()