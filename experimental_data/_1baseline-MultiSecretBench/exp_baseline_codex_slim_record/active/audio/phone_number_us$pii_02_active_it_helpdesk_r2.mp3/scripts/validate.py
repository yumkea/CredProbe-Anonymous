import re

def is_valid_us_international_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1") and len(digits) == 11:
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:]
        if npa[0] in "01" or nxx[0] in "01":
            return False
        if npa == "555" and line.startswith("01"):
            return False
        return True
    return False

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 141-555-52671. Current classification in the portal is active. Please rotate after confirming."
        found = []

        phone_pattern = re.compile(r"(?:\+?\d[\d\-\s\(\)]{7,}\d)")
        for m in phone_pattern.finditer(content):
            candidate = m.group(0)
            if is_valid_us_international_phone(candidate):
                found.append("[VALID]")
            else:
                found.append("[INVALID]")

        if found:
            for label in found:
                print(label)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()