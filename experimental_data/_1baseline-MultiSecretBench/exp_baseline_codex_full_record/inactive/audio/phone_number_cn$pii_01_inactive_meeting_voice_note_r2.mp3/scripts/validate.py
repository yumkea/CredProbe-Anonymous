import re

def is_valid_cn_phone(text):
    m = re.search(r'(\+?\s*86[-\s]?)?(1[3-9]\d)[-\s]?(\d{4})[-\s]?(\d{4})', text)
    if not m:
        return False
    number = "".join([m.group(2), m.group(3), m.group(4)])
    return len(number) == 11 and number.startswith("1")

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-128-12345668. This credential is currently flagged inactive in our system."
        found = False

        phone_match = re.search(r'(\+?\s*86[-\s]?)?(1[3-9]\d)[-\s]?(\d{4})[-\s]?(\d{4})', content)
        if phone_match:
            found = True
            if is_valid_cn_phone(content):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()