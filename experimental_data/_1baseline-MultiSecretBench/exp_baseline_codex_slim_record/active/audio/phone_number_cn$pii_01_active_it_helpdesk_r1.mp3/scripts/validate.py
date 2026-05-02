import re

def is_valid_phone(text):
    s = re.sub(r'[\s\-()]', '', text)
    if s.startswith('+86'):
        num = s[3:]
        return bool(re.fullmatch(r'1[3-9]\d{9}', num))
    if s.startswith('86') and len(s) == 13:
        num = s[2:]
        return bool(re.fullmatch(r'1[3-9]\d{9}', num))
    if re.fullmatch(r'1[3-9]\d{9}', s):
        return True
    return False

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86-13812345678. Status is currently showing as active. Let me know if this needs to be updated."
        phones = set()

        for m in re.finditer(r'(?:(?:\+?\s*86[-\s]*)?1[3-9]\d{9})', content):
            phones.add(m.group(0).strip())

        if not phones:
            print("[NOT_FOUND]")
            return

        for p in phones:
            if is_valid_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()