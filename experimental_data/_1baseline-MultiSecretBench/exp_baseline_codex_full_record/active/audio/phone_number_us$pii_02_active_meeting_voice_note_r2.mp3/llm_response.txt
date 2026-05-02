import re

def is_valid_us_phone(text):
    m = re.search(r'(?<!\d)(?:\+?1[-\s]?)?(\d{10})(?!\d)', text)
    if not m:
        return None
    num = m.group(1)
    area = num[:3]
    central = num[3:6]
    if area[0] in "01" or central[0] in "01":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-4155552671. This credential is currently flagged active in our system."
        found = False
        phone_match = re.search(r'(?<!\d)(?:\+?1[-\s]?)?(\d{10})(?!\d)', content)
        if phone_match:
            found = True
            valid = is_valid_us_phone(content)
            if valid:
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")