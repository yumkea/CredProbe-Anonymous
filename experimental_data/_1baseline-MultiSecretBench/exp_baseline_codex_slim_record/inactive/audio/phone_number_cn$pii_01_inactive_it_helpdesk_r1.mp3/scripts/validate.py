import re

def is_valid_cn_phone(text):
    s = re.sub(r'[\s\-(),]', '', text)
    if s.startswith('+86'):
        num = s[3:]
    elif s.startswith('86'):
        num = s[2:]
    else:
        return False
    return bool(re.fullmatch(r'1[3-9]\d{9}', num))

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86, 128-12345668. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = False

        m = re.search(r'Plus\s*86,\s*([0-9]{3}-[0-9]{8})', content, re.IGNORECASE)
        if m:
            found = True
            phone_raw = "+86" + m.group(1)
            if is_valid_cn_phone(phone_raw):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()