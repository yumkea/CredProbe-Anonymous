import re

def is_valid_e164_like_us(text):
    s = re.sub(r'[\s\-\(\)]', '', text.strip())
    if not re.fullmatch(r'\+?\d{10,15}', s):
        return False
    if s.startswith('+'):
        digits = s[1:]
    else:
        digits = s
    if digits.startswith('1') and len(digits) == 11:
        npa = digits[1:4]
        nxx = digits[4:7]
        line = digits[7:]
        if npa[0] in '01' or nxx[0] in '01':
            return False
        if nxx == "555" and line.startswith("0"):
            return False
        return True
    return False

def main():
    try:
        content = "Yesterday I validated the US phone number for staging. The value is plus 11115552671, which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        found = False

        m = re.search(r'plus\s+(\d{10,15})', content, re.IGNORECASE)
        if m:
            found = True
            candidate = "+" + m.group(1)
            if is_valid_e164_like_us(candidate):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()