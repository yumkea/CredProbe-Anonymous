import re

def is_valid_cn_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("86"):
        local = digits[2:]
    elif digits.startswith("0086"):
        local = digits[4:]
    else:
        local = digits
    return bool(re.fullmatch(r"1[3-9]\d{9}", local))

def main():
    try:
        content = "Yesterday I validated the China phone number for staging. The value is plus 861-3812345678. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        matches = re.findall(r"(?:\+|00)?\d[\d\-\s]{8,}\d", content)
        found = False
        for m in matches:
            found = True
            print("[VALID]" if is_valid_cn_phone(m) else "[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()