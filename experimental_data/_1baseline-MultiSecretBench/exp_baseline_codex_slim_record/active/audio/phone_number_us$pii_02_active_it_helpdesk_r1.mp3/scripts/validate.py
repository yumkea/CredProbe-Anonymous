import re

def is_valid_us_phone(text):
    m = re.search(r'(?i)(?:\+?1[-\s]?)?(\d{10})\b', text)
    if not m:
        return False
    num = m.group(1)
    if len(num) != 10:
        return False
    if num[0] in "01" or num[3] in "01":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-4155552671. Status is currently showing as active. Let me know if this needs to be updated."
        found = False

        phone_match = re.search(r'(?i)(?:plus\s*)?1[-\s]?(\d{10})\b', content)
        if phone_match:
            found = True
            print("[VALID]" if is_valid_us_phone(phone_match.group(0)) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")