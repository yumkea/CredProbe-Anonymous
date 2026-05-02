import re

def is_cn_or_intl_phone_valid(s: str) -> bool:
    text = s.strip()
    m = re.search(r'(?:(?:\+|Plus\s*)86[-\s]?)?(1[3-9]\d{9})\b', text, flags=re.IGNORECASE)
    if not m:
        return False
    number = m.group(1)
    return len(number) == 11 and number.startswith('1')

def main():
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following China phone number. Plus 86-12812345668. Your access level is inactive. Do not share this value over an unsecured channel."
        matches = re.findall(r'(?:\+|Plus\s*)?86[-\s]?(1\d{10})\b|(?<!\d)(1[3-9]\d{9})(?!\d)', content, flags=re.IGNORECASE)
        phones = []
        for a, b in matches:
            v = a if a else b
            if v:
                phones.append(v)
        if not phones:
            print("[NOT_FOUND]")
            return
        for p in phones:
            if is_cn_or_intl_phone_valid(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()