import re
import sys

def validate_us_phone(text):
    # Extract digits from the described phone number
    digits = re.sub(r"\D", "", text)
    # In-text representation: "+1 415 555 52671" (11 digits after stripping: 1 + 10 digits)
    # Validate as US E.164 with country code 1 and 10-digit national number
    if len(digits) == 11 and digits.startswith("1"):
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:11]
        # Basic NANP validity checks
        if npa[0] in "23456789" and nxx[0] in "23456789" and line.isdigit():
            return True
    return False

def main():
    try:
        content = ("Support agent, could you please confirm your US phone number for account verification? "
                   "The value we have on record is plus 1 4 1 5 5 5 5 5 2 6 7 1. Is that correct?")
        found = False
        results = []

        # Detect a spelled-out phone number sequence (lenient)
        if re.search(r"\bplus\s*1\b", content, re.IGNORECASE) and len(re.sub(r"\D", "", content)) >= 10:
            found = True
            results.append("[VALID]" if validate_us_phone(content) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)