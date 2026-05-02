import re

def luhn_check(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if not (16 <= len(digits) <= 19):
        return False
    total = 0
    reverse_digits = digits[::-1]
    for i, ch in enumerate(reverse_digits):
        d = ord(ch) - ord('0')
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. 378,282,246,310,005. This credential is currently flagged active in our system."
        candidates = re.findall(r"(?:\d[\d,\s-]{10,}\d)", text)
        found = False
        for c in candidates:
            cleaned = re.sub(r"[,\s-]", "", c)
            if cleaned.isdigit() and 13 <= len(cleaned) <= 19:
                found = True
                if luhn_check(cleaned):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()