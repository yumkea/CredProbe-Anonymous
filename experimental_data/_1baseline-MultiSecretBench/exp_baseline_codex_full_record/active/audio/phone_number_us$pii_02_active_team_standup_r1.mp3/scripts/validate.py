import re

def is_valid_us_like_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:]
    elif len(digits) == 10:
        npa = digits[0:3]
        nxx = digits[3:6]
        line = digits[6:]
    else:
        return False
    if npa[0] in ("0", "1"):
        return False
    if nxx[0] in ("0", "1"):
        return False
    if nxx == "555":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        content = "Quick update on the credential rotation task. The US phone number under review is plus 141-555-52671. Marking it active and moving to the next item."
        matches = re.findall(r"(?:\+?\d[\d\-\s\(\)]{7,}\d)", content)
        results = []
        for m in matches:
            if is_valid_us_like_phone(m):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()