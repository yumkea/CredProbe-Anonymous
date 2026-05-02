import re

def validate_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("00"):
        t = "+" + t[2:]
    if t.startswith("+"):
        digits = t[1:]
        if not digits.isdigit():
            return False
        if not (8 <= len(digits) <= 15):
            return False
        if digits.startswith("86"):
            rest = digits[2:]
            return bool(re.fullmatch(r"1[3-9]\d{9}", rest))
        return True
    return False

def main():
    found = []

    text = "Hi, you have reached the IT support line. For ticket resolution, the China phone number has been set to plus 861-3812345678. Current classification in the portal is active. Please rotate after confirming."
    m = re.search(r"\bplus\s*([0-9][0-9\-\s]{6,}[0-9])\b", text, re.IGNORECASE)
    if m:
        found.append(m.group(1))

    if not found:
        print("[NOT_FOUND]")
        return

    for ph in found:
        try:
            print("[VALID]" if validate_phone(ph) else "[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()