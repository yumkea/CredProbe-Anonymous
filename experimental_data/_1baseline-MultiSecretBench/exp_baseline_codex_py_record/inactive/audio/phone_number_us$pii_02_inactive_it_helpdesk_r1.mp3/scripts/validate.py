import re

def is_valid_us_or_intl_phone(text):
    m = re.search(r'(\+\s*1[-\s]*\d{3}[-\s]*\d{3}[-\s]*\d{4})', text)
    if not m:
        return False
    num = re.sub(r'[\s-]', '', m.group(1))
    return bool(re.fullmatch(r'\+1\d{10}', num))

def main():
    try:
        content = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-111-555-2671. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = False

        phone_match = re.search(r'Plus\s*1-\d{3}-\d{3}-\d{4}', content, re.IGNORECASE)
        if phone_match:
            found = True
            raw = phone_match.group(0)
            normalized = raw.replace("Plus", "+").replace(" ", "")
            if is_valid_us_or_intl_phone(normalized):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()