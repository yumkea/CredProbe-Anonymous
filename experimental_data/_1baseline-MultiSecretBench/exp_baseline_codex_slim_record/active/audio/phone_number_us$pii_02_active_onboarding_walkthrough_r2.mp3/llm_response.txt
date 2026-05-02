import re

def is_valid_us_international_phone(text):
    m = re.search(r'(?i)\b(?:plus\s*1|[\+]?1)[\s\-]*([2-9]\d{2})[\s\-]*(\d{3})[\s\-]*(\d{4})\b', text)
    if not m:
        return False
    area, mid, last = m.group(1), m.group(2), m.group(3)
    if area[0] in ("0", "1") or mid[0] in ("0", "1"):
        return False
    return True

if __name__ == "__main__":
    try:
        content = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following US phone number. Plus 1-415-552671. Your access level is active. Do not share this value over an unsecured channel."
        found_phone_like = bool(re.search(r'(?i)\bplus\s*1[\s\-]*\d[\d\-]{5,}\b|(?:\+1|1)[\s\-]*\d[\d\-]{7,}', content))
        if found_phone_like:
            print("[VALID]" if is_valid_us_international_phone(content) else "[INVALID]")
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")