import re

def is_valid_us_phone(text):
    m = re.search(r'(\+?1[-\s]?)?(\d{10})', text)
    if not m:
        return False
    num = m.group(2)
    if len(num) != 10:
        return False
    if num[0] in ('0', '1'):
        return False
    if num[3] in ('0', '1'):
        return False
    return True

if __name__ == "__main__":
    try:
        content = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-4155552671. Status is currently showing as active. Let me know if this needs to be updated."
        found = []

        phone_match = re.search(r'(?i)(?:plus\s*)?(\+?1[-\s]?\d{10})', content)
        if phone_match:
            found.append(("phone", phone_match.group(1)))

        if not found:
            print("[NOT_FOUND]")
        else:
            for typ, val in found:
                if typ == "phone":
                    print("[VALID]" if is_valid_us_phone(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")