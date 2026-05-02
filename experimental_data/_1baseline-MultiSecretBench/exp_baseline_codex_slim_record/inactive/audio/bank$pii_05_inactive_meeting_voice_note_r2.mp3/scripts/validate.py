import re

def luhn_check(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if not (16 <= len(digits) <= 19):
        return False
    total = 0
    reverse_digits = digits[::-1]
    for i, ch in enumerate(reverse_digits):
        n = ord(ch) - ord('0')
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. 378,282,246,310,006. This credential is currently flagged inactive in our system."
        found_any = False

        for m in re.finditer(r"\b(?:\d[,\s-]?){13,22}\d\b", text):
            candidate = m.group(0)
            digits = re.sub(r"\D", "", candidate)
            if 15 <= len(digits) <= 19:
                found_any = True
                if luhn_check(digits):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()