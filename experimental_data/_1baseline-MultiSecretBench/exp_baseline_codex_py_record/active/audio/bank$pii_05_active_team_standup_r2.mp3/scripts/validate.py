import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 12 or len(digits) > 19:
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
        text = "Yesterday I validated the bank card number for staging. The value is 378282246310005. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        found = False
        for c in candidates:
            found = True
            if luhn_check(c):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()