import re

def is_valid_us_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[0:3]
    nxx = digits[3:6]
    line = digits[6:10]
    if npa[0] in ("0", "1") or nxx[0] in ("0", "1"):
        return False
    if npa == "555" or nxx == "555":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-415-5552671. Please confirm this matches your records. The account is currently active."
        matches = re.findall(r'(?:\+?\s*1[\s\-\.]*)?\(?\d{3}\)?[\s\-\.]*\d{3}[\s\-\.]*\d{4}', content)
        if not matches:
            print("[NOT_FOUND]")
            return
        for m in matches:
            if is_valid_us_phone(m):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()