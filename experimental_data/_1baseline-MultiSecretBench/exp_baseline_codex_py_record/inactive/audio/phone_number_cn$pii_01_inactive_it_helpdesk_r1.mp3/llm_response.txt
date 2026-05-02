import re

def is_valid_cn_phone(text):
    s = re.sub(r'[\s\-(),]', '', text)
    if s.startswith('+86'):
        s = s[3:]
    elif s.startswith('86') and len(s) > 11:
        s = s[2:]
    if re.fullmatch(r'1[3-9]\d{9}', s):
        return True
    return False

if __name__ == "__main__":
    try:
        content = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86, 128-12345668. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = False

        m = re.search(r'Plus\s*86,\s*([0-9]{3}-[0-9]{8})', content, re.IGNORECASE)
        if m:
            found = True
            phone = "+86" + m.group(1)
            if is_valid_cn_phone(phone):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")