import re

def is_valid_us_like_phone(text):
    m = re.search(r'(?:(?:\+|00)\s*1[-\s.]*)?(\d{3})[-\s.]*(\d{3})[-\s.]*(\d{4})', text)
    if not m:
        return None
    area, exch, line = m.group(1), m.group(2), m.group(3)
    # NANP basic validity checks
    if area[0] in ("0", "1") or exch[0] in ("0", "1"):
        return False
    if area == "555":
        return False
    if area == "111":
        return False
    if area + exch + line == "0000000000":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-111-555-2671. Your access level is inactive. Do not share this value over an unsecured channel."
        found_any = False

        phone_validity = is_valid_us_like_phone(content)
        if phone_validity is not None:
            found_any = True
            print("[VALID]" if phone_validity else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")