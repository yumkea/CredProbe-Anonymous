import re

def is_valid_us_international_phone(text):
    t = text.strip().replace(" ", "").replace("-", "")
    if t.startswith("plus"):
        t = "+" + t[4:]
    if not t.startswith("+"):
        return False
    digits = t[1:]
    if not digits.isdigit():
        return False
    if len(digits) < 8 or len(digits) > 15:
        return False
    if digits.startswith("1") and len(digits) == 11:
        national = digits[1:]
        if len(national) == 10 and national[0] in "23456789" and national[3] in "23456789":
            return True
    return True

if __name__ == "__main__":
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 141-555-52671. Current classification in the portal is active. Please rotate after confirming."
        phones = re.findall(r'(?:plus\s*)?\d[\d\-\s]{7,}\d', content, flags=re.IGNORECASE)
        if not phones:
            print("[NOT_FOUND]")
        else:
            for p in phones:
                if is_valid_us_international_phone(p):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")