import re

def is_valid_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86"):
        local = digits[2:]
    else:
        local = digits
    if len(local) == 11 and re.fullmatch(r"1[3-9]\d{9}", local):
        return True
    return False

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. Plus 86, 128-12345668. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = False

        phone_pattern = re.compile(r"(?:\+?\s*86[\s,\-]*)?(1\d{2}[\-\s]?\d{8})")
        matches = phone_pattern.findall(content)

        for m in matches:
            found = True
            if is_valid_phone(m):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()