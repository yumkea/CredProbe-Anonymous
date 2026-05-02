import re

def is_valid_cn_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86") and len(digits) == 13:
        core = digits[2:]
    elif len(digits) == 11:
        core = digits
    else:
        return False
    return re.fullmatch(r"1[3-9]\d{9}", core) is not None

if __name__ == "__main__":
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. Plus 86-13812345678. This credential is currently flagged active in our system."
        matches = re.findall(r"(?:\+?\s*86[-\s]?)?1[3-9]\d{9}", content)
        if not matches:
            print("[NOT_FOUND]")
        else:
            for m in matches:
                print("[VALID]" if is_valid_cn_phone(m) else "[INVALID]")
    except Exception:
        print("[INVALID]")