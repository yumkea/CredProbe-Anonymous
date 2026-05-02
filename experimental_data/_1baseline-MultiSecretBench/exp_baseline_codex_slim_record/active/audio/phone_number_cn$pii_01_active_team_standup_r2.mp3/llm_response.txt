import re

def is_valid_phone(text):
    s = re.sub(r'[\s\-()]+', '', text)
    if s.startswith("plus"):
        s = "+" + s[4:]
    if not s.startswith("+"):
        return False
    digits = re.sub(r'\D', '', s)
    if not digits.startswith("86"):
        return False
    cn = digits[2:]
    return bool(re.fullmatch(r'1[3-9]\d{9}', cn))

if __name__ == "__main__":
    try:
        findings = ["plus 861-3812345678"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for v in findings:
                print("[VALID]" if is_valid_phone(v) else "[INVALID]")
    except Exception:
        print("[INVALID]")