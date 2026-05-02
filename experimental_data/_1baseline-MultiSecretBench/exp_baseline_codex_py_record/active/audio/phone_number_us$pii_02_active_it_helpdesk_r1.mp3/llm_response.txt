import re

def is_valid_us_phone(text):
    m = re.search(r'(?i)\b(?:plus\s*1[-\s]*)?(?:\+?1[-\s]*)?(\d{10})\b', text)
    if not m:
        return None
    digits = m.group(1)
    if len(digits) != 10:
        return False
    area = digits[:3]
    exchange = digits[3:6]
    if area[0] in "01" or exchange[0] in "01":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-4155552671. Status is currently showing as active. Let me know if this needs to be updated."
        result = is_valid_us_phone(content)
        if result is None:
            print("[NOT_FOUND]")
        elif result:
            print("[VALID]")
        else:
            print("[INVALID]")
    except Exception:
        print("[INVALID]")