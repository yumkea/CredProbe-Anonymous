import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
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
        text = "Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310005. Current classification in the portal is active. Please rotate after confirming."
        found = []

        for m in re.finditer(r'(?<!\d)(\d{13,19})(?!\d)', text):
            num = m.group(1)
            found.append(("card_number", num))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, value in found:
            if typ == "card_number":
                if luhn_check(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()