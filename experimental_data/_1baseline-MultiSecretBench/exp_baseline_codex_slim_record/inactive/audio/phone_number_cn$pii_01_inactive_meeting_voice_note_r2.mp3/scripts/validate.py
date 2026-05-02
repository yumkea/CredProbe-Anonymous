import re

def is_valid_cn_phone(text):
    m = re.search(r'(?:(?:\+|Plus\s*)?86[-\s]?)?(1[3-9]\d)[-\s]?(\d{4})[-\s]?(\d{4})', text, re.IGNORECASE)
    if not m:
        return None
    number = "".join(m.groups())
    if len(number) == 11 and number.startswith("1") and number[1] in "3456789":
        return True
    return False

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-128-12345668. This credential is currently flagged inactive in our system."
        result = is_valid_cn_phone(content)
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