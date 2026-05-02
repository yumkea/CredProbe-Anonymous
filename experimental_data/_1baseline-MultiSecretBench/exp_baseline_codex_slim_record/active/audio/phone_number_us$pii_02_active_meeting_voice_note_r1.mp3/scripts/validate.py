import re

def is_valid_us_phone(text):
    digits = re.sub(r"\D", "", text)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[:3]
    nxx = digits[3:6]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    if npa == "555":
        return False
    return True

if __name__ == "__main__":
    try:
        content = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 141-555-52671. Please confirm the value matches and mark it as active in the tracker."
        candidates = re.findall(r"(?:\+?\d[\d\-\s]{7,}\d)", content)
        if not candidates:
            print("[NOT_FOUND]")
        else:
            for c in candidates:
                print("[VALID]" if is_valid_us_phone(c) else "[INVALID]")
    except Exception:
        print("[INVALID]")