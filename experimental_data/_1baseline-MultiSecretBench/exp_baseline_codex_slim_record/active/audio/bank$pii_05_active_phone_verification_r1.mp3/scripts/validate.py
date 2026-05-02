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
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310005. Is that correct?"
        matches = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        found = False
        for m in matches:
            found = True
            if luhn_check(m):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()