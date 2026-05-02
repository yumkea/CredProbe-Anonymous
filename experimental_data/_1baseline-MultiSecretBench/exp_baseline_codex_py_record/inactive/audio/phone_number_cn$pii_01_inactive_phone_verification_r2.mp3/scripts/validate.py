import re

def is_valid_cn_phone_with_country(text):
    m = re.search(r'(\+?\s*86[-\s]?)?(1[3-9]\d{9})', text)
    if not m:
        return False
    number = m.group(2)
    return len(number) == 11 and number.startswith('1') and number[1] in '3456789'

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the China phone number. Plus 86-12812345668. Please confirm this matches your records. The account is currently inactive."
        found = False

        phone_match = re.search(r'(?:\+?\s*86[-\s]?|Plus\s*86[-\s]?)(1\d{10})', content, re.IGNORECASE)
        if phone_match:
            found = True
            phone_text = "+86-" + phone_match.group(1)
            if is_valid_cn_phone_with_country(phone_text):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()