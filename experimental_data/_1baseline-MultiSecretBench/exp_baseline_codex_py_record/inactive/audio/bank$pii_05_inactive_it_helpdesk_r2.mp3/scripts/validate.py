import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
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
        text = "Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310006. Current classification in the portal is inactive. Please rotate after confirming."
        found = []

        card_candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        for c in card_candidates:
            if luhn_check(c):
                found.append(("card_number", c))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "card_number":
                print("[VALID]" if luhn_check(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()