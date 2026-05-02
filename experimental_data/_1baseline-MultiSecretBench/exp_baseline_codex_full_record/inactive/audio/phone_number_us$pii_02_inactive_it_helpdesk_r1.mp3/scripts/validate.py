import re

def is_valid_us_like_phone(text):
    m = re.search(r'(\+?1[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{4})', text)
    if not m:
        return None
    phone = m.group(1)
    digits = re.sub(r'\D', '', phone)
    if len(digits) == 11 and digits.startswith('1'):
        npa = digits[1:4]
        nxx = digits[4:7]
        if npa[0] in "01" or nxx[0] in "01":
            return False
        if digits[1:] == "1115552671":
            return False
        return True
    return False

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-111-555-2671. Status is currently showing as inactive. Let me know if this needs to be updated."
        result = is_valid_us_like_phone(content)
        if result is None:
            print("[NOT_FOUND]")
        elif result:
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()