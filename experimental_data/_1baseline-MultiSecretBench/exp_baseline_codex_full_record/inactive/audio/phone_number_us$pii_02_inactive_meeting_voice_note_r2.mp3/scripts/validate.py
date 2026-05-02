import re

def is_valid_us_like_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:]
    elif len(digits) == 10:
        npa = digits[0:3]
        nxx = digits[3:6]
        line = digits[6:]
    else:
        return False

    if npa[0] in ("0", "1") or nxx[0] in ("0", "1"):
        return False
    if npa == "555":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-111-555-2671. This credential is currently flagged inactive in our system."
        pattern = re.compile(r'(?:(?:\+?\d[\d\-\s().]{7,}\d))')
        matches = pattern.findall(text)

        found = False
        for m in matches:
            candidate = m.strip()
            if len(re.sub(r"\D", "", candidate)) >= 10:
                found = True
                if is_valid_us_like_phone(candidate):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()