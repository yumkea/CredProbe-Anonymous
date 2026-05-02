import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not (16 <= len(digits) <= 19):
        return False
    total = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,005. Please confirm this matches your records. The account is currently active."
        found = False

        # Detect potential card numbers with separators
        candidates = re.findall(r'(?:\d[\s,\-]*){13,25}\d', text)
        for c in candidates:
            num = re.sub(r'\D', '', c)
            if 15 <= len(num) <= 19:
                found = True
                if luhn_check(num):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()