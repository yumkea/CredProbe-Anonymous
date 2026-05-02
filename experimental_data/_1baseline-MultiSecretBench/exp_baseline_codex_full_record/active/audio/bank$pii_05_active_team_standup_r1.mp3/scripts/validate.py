import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not digits:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0

def main():
    try:
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310005. Marking it active and moving to the next item."
        found = False

        for m in re.finditer(r'(?<!\d)(\d{13,19})(?!\d)', text):
            num = m.group(1)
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