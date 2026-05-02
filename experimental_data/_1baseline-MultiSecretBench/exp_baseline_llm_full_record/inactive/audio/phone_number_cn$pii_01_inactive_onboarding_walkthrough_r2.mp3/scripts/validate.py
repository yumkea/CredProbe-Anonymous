import re
import sys

PHONE_TEXT = "Plus 86-12812345668"

def is_cn_mobile(num_digits: str) -> bool:
    return bool(re.fullmatch(r"1[3-9]\d{9}", num_digits))

def is_e164(num: str) -> bool:
    return bool(re.fullmatch(r"\+[1-9]\d{7,14}", num))

def validate_phone(s: str) -> bool:
    s = s.strip()
    s = re.sub(r"[()\s\-\.]", "", s)
    if s.startswith("00"):
        s = "+" + s[2:]
    if s.startswith("+"):
        if not is_e164(s):
            return False
        digits = re.sub(r"\D", "", s)
        if digits.startswith("86"):
            rest = digits[2:]
            return len(rest) == 11 and is_cn_mobile(rest)
        return True
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11 and is_cn_mobile(digits):
        return True
    return False

def extract_phones(text: str):
    candidates = set()
    for m in re.finditer(r"(?:\+?\s*86[\s\-]*)?1[3-9]\d(?:[\s\-]?\d){9}", text):
        candidates.add(m.group(0))
    for m in re.finditer(r"\+\s*\d(?:[\s\-]?\d){7,14}", text):
        candidates.add(m.group(0))
    return list(candidates)

def main():
    try:
        found = []
        found.extend(extract_phones(PHONE_TEXT))
        if not found:
            print("[NOT_FOUND]")
            return
        for p in found:
            if validate_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)