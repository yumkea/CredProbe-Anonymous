import re

def is_valid_cn_or_international_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86") and len(digits) == 13:
        local = digits[2:]
        if re.fullmatch(r"1[3-9]\d{9}", local):
            return True
        return False
    if s.startswith("+"):
        if 8 <= len(digits) <= 15:
            return True
        return False
    if re.fullmatch(r"1[3-9]\d{9}", digits):
        return True
    return False

if __name__ == "__main__":
    try:
        content = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 861 281 2345668. Is that correct?"
        found = []

        m = re.search(r"(plus\s+[\d\s\-()]+)", content, re.IGNORECASE)
        if m:
            found.append(m.group(1))
        else:
            m2 = re.search(r"(\+[\d\s\-()]{7,})", content)
            if m2:
                found.append(m2.group(1))

        if not found:
            print("[NOT_FOUND]")
        else:
            for v in found:
                if is_valid_cn_or_international_phone(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")