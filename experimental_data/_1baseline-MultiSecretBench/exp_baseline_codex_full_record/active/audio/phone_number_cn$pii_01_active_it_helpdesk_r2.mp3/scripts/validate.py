import re

def is_placeholder(v: str) -> bool:
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "changeme", "todo", "<placeholder>",
        "example", "test", "dummy", "null", "none", "na", "n/a"
    }
    return low in placeholders or low.startswith("your_") or low.endswith("_here")

def normalize_phone_text_to_number(text: str):
    t = text.lower()
    t = t.replace("plus", "+")
    candidates = re.findall(r'\+?\d[\d\-\s]{7,}\d', t)
    for c in candidates:
        digits = re.sub(r'\D', '', c)
        if c.strip().startswith('+'):
            num = '+' + digits
        else:
            num = digits
        if len(digits) >= 10:
            return num
    return None

def validate_phone(num: str) -> bool:
    if not num or is_placeholder(num):
        return False
    digits = re.sub(r'\D', '', num)
    if num.startswith('+'):
        if not re.fullmatch(r'\+\d{10,15}', num):
            return False
    else:
        if not re.fullmatch(r'\d{10,15}', digits):
            return False
    # China mainland mobile: +86 1[3-9]XXXXXXXXX or 1[3-9]XXXXXXXXX
    if digits.startswith('86') and len(digits) == 13:
        return re.fullmatch(r'86[3-9]\d{9}', digits[1:]) is not None or re.fullmatch(r'861[3-9]\d{9}', digits) is not None
    if len(digits) == 11 and digits.startswith('1'):
        return re.fullmatch(r'1[3-9]\d{9}', digits) is not None
    # International leniency
    return 10 <= len(digits) <= 15

def main():
    try:
        content = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 861-3812345678. Current classification in the portal is active. Please rotate after confirming."
        findings = []

        phone = normalize_phone_text_to_number(content)
        if phone:
            findings.append(("phone", phone))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "phone":
                print("[VALID]" if validate_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()