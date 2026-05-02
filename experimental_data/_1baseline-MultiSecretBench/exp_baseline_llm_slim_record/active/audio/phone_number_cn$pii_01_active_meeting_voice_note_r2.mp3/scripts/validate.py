import re
import sys

def validate_cn_phone(text):
    m = re.search(r'\+?\s*86[-\s]?(1[3-9]\d)[-\s]?(\d{4})[-\s]?(\d{4})\b', text)
    if not m:
        return None
    number = "1" + m.group(1)[1:] + m.group(2) + m.group(3)
    if not re.fullmatch(r'1[3-9]\d{9}', number):
        return False
    return True

def main():
    content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-13812345678. This credential is currently flagged active in our system."
    try:
        found_any = False

        phone_ok = validate_cn_phone(content)
        if phone_ok is not None:
            found_any = True
            print("[VALID]" if phone_ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()