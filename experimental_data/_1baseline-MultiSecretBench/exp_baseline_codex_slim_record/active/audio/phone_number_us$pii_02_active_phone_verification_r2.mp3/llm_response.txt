import re

def is_us_phone_valid(text):
    m = re.search(r'Plus\s*1[-\s]*([2-9]\d{2})[-\s]*(\d{3})[-\s]*(\d{4})', text, re.IGNORECASE)
    if not m:
        return False
    area, exch, line = m.groups()
    if area[0] in ("0", "1") or exch[0] in ("0", "1"):
        return False
    return True

if __name__ == "__main__":
    try:
        content = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-415-5552671. Please confirm this matches your records. The account is currently active."
        found_phone = re.search(r'Plus\s*1[-\s]*\d{3}[-\s]*\d{7}', content, re.IGNORECASE) is not None
        if not found_phone:
            print("[NOT_FOUND]")
        else:
            print("[VALID]" if is_us_phone_valid(content) else "[INVALID]")
    except Exception:
        print("[INVALID]")