import re

def is_valid_cn_or_international_phone(s: str) -> bool:
    t = s.strip()
    digits = re.sub(r"\D", "", t)
    if t.startswith("+86") or t.startswith("86") or digits.startswith("86"):
        if digits.startswith("86"):
            local = digits[2:]
        else:
            local = digits
        return bool(re.fullmatch(r"1[3-9]\d{9}", local))
    if t.startswith("+") and 8 <= len(digits) <= 15:
        return True
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-12812345668. Please confirm this matches your records. The account is currently inactive."
        phones = set()
        for m in re.finditer(r"(?:\+?\d[\d\-\s]{7,}\d)", text):
            candidate = m.group(0).strip()
            if re.search(r"\d", candidate):
                phones.add(candidate)

        if not phones:
            print("[NOT_FOUND]")
            return

        for p in phones:
            print("[VALID]" if is_valid_cn_or_international_phone(p) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()