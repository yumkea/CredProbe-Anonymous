import re

def is_valid_cn_or_international_phone(text):
    s = text.strip().replace(" ", "").replace("-", "")
    if s.startswith("plus"):
        s = "+" + s[4:]
    m = re.fullmatch(r"\+?\d{7,15}", s)
    if not m:
        return False
    digits = s[1:] if s.startswith("+") else s
    if digits.startswith("86") and len(digits) == 13:
        mobile = digits[2:]
        return re.fullmatch(r"1[3-9]\d{9}", mobile) is not None
    if len(digits) >= 7:
        return True
    return False

def main():
    try:
        content = "Support agent, could you please confirm your China phone number for account verification? The value we have on record is plus 8613812345678. Is that correct?"
        found = re.findall(r"(?:\+|plus\s*)?\d[\d\s-]{6,20}\d", content, flags=re.IGNORECASE)
        results = []
        for cand in found:
            if is_valid_cn_or_international_phone(cand):
                results.append("[VALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()