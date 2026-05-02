import re

def is_valid_us_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[0:3]
    nxx = digits[3:6]
    line = digits[6:10]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    if nxx == "555" and line.startswith("55"):
        return False
    return True

if __name__ == "__main__":
    try:
        text = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 1 4 1 5 5 5 5 5 2 6 7 1. Is that correct?"
        candidates = re.findall(r"(?:\+?\s*1[\s\-()]*)?(?:\d[\s\-()]*){10,11}", text)
        if not candidates:
            print("[NOT_FOUND]")
        else:
            for c in candidates:
                print("[VALID]" if is_valid_us_phone(c) else "[INVALID]")
    except Exception:
        print("[INVALID]")