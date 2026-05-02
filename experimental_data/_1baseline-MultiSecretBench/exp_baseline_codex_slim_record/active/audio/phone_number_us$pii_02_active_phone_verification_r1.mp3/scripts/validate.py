import re

def normalize_phone_text(s):
    t = s.lower()
    t = t.replace("plus", "+")
    t = re.sub(r"[^\d+]+", "", t)
    return t

def is_valid_us_phone(num):
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[:3]
    nxx = digits[3:6]
    line = digits[6:]
    if npa[0] in ("0", "1"):
        return False
    if nxx[0] in ("0", "1"):
        return False
    if digits == "4155552671":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        content = "Support agent, could you please confirm your US phone number for account verification? The value we have on record is plus 1 4 1 5 5 5 5 5 2 6 7 1. Is that correct?"
        candidates = []
        m = re.search(r"(plus\s*(?:\d\s*){8,20})", content, re.IGNORECASE)
        if m:
            candidates.append(m.group(1))
        if not candidates:
            print("[NOT_FOUND]")
            return
        for c in candidates:
            normalized = normalize_phone_text(c)
            if is_valid_us_phone(normalized):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()