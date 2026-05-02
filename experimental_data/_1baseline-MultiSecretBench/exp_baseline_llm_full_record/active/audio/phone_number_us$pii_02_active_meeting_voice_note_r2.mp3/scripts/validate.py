import re

def validate_us_phone(phone: str) -> bool:
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area, exch, line = digits[:3], digits[3:6], digits[6:]
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    if area == "911":
        return False
    return True

def main():
    found_any = False
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-4155552671. This credential is currently flagged active in our system.\n"
        candidates = set()
        for m in re.finditer(r"(?:\+?1[\s\-\.\(]*)?(?:\(?\d{3}\)?[\s\-\.\)]*)\d{3}[\s\-\.\)]*\d{4}\b", text):
            candidates.add(m.group(0).strip())
        for c in sorted(candidates):
            found_any = True
            print("[VALID]" if validate_us_phone(c) else "[INVALID]")
    except Exception:
        if found_any:
            print("[INVALID]")
        else:
            print("[NOT_FOUND]")
        return
    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()