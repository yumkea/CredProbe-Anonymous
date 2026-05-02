import re

def is_valid_us_like_phone(num: str) -> bool:
    digits = re.sub(r"\D", "", num)
    if len(digits) == 11 and digits.startswith("1"):
        core = digits[1:]
    elif len(digits) == 10:
        core = digits
    else:
        return False
    area = core[:3]
    exch = core[3:6]
    line = core[6:]
    if area == "000" or exch == "000" or line == "0000":
        return False
    if area[0] in "01" or exch[0] in "01":
        return False
    return True

def main():
    text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-111-555-2671. This credential is currently flagged inactive in our system."
    found = re.findall(r"(?:\+?\d[\d\-\s\(\)]{7,}\d)", text)
    if not found:
        print("[NOT_FOUND]")
        return
    for candidate in found:
        if is_valid_us_like_phone(candidate):
            print("[VALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")