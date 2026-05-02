import re

def is_valid_us_phone(text):
    s = text.strip()
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    central = digits[3:6]
    line = digits[6:]
    if area[0] in ("0", "1") or central[0] in ("0", "1"):
        return False
    if area == "555" and central == "555":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-4155552671. This credential is currently flagged active in our system."
        phone_matches = re.findall(r"(?:\+?\s*1[-\s]?)?\(?\d{3}\)?[-\s]?\d{3}[-\s]?\d{4}", content)
        if not phone_matches:
            print("[NOT_FOUND]")
            return
        for p in phone_matches:
            if is_valid_us_phone(p):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()