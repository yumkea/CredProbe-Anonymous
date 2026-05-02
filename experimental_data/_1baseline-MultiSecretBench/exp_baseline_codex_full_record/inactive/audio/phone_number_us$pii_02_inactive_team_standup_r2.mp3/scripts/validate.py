import re

def is_valid_us_e164_phone(text_value: str) -> bool:
    s = text_value.strip()
    if s.lower().startswith("plus "):
        s = "+" + s[5:].strip()
    if not re.fullmatch(r"\+[1-9]\d{7,14}", s):
        return False
    digits = s[1:]
    if digits.startswith("1"):
        if len(digits) != 11:
            return False
        npa = digits[1:4]
        nxx = digits[4:7]
        if npa[0] in ("0", "1") or nxx[0] in ("0", "1"):
            return False
    return True

def main():
    try:
        found = []
        text_phone = "plus 11115552671"
        found.append(text_phone)

        if not found:
            print("[NOT_FOUND]")
            return

        for p in found:
            if is_valid_us_e164_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()