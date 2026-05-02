import re

def is_valid_us_phone(number: str) -> bool:
    s = number.strip()
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa, nxx, xxxx = digits[:3], digits[3:6], digits[6:]
    if npa[0] in ("0", "1") or nxx[0] in ("0", "1"):
        return False
    if npa == "555" and nxx == "010":
        return False
    if npa == "111":
        return False
    if xxxx == "0000":
        return False
    return True

def main():
    results = []
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-111-555-2671. This credential is currently flagged inactive in our system."
        matches = re.findall(r"(?:\+?\s*1[-\s]*)?\d{3}[-\s]\d{3}[-\s]\d{4}", text)
        for m in matches:
            results.append("[VALID]" if is_valid_us_phone(m) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()