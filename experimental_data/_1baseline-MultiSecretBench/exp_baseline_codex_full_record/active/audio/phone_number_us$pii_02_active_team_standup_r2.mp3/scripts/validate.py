import re

def is_valid_international_phone(text):
    s = text.strip().replace(" ", "")
    if s.startswith("plus"):
        s = "+" + s[4:]
    if not s.startswith("+"):
        return False
    digits = s[1:]
    if not digits.isdigit():
        return False
    if len(digits) < 8 or len(digits) > 15:
        return False
    return True

if __name__ == "__main__":
    try:
        findings = []

        phone_value = "plus 14155552671"
        findings.append(phone_value)

        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if is_valid_international_phone(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")