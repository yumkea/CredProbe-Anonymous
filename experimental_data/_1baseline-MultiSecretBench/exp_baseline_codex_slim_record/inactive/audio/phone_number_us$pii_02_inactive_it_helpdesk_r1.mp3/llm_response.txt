import re

def is_valid_us_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    central = digits[3:6]
    line = digits[6:]
    if area[0] in "01" or central[0] in "01":
        return False
    if area == "000" or central == "000" or line == "0000":
        return False
    if area == "111":
        return False
    return True

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. Plus 1-111-555-2671. Status is currently showing as inactive. Let me know if this needs to be updated."
        pattern = re.compile(r"(?:\+?\s*1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}")
        matches = pattern.findall(text)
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