import re

def is_valid_us_phone_like(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        core = digits[1:]
    elif len(digits) == 10:
        core = digits
    else:
        return False
    area = core[:3]
    exch = core[3:6]
    line = core[6:]
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "555":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 141-555-52671. Current classification in the portal is active. Please rotate after confirming."
        found = re.findall(r'(?:\+?\d[\d\-\s]{7,}\d)', content)
        results = []
        for m in found:
            if is_valid_us_phone_like(m):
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