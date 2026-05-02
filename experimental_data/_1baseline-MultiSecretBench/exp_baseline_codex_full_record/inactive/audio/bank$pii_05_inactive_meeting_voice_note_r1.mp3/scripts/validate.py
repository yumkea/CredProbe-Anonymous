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
        text = "Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310006. Please confirm the value matches and mark it as inactive in the tracker."
        found = []

        card_candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        for c in card_candidates:
            found.append(("card_number", c))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "card_number":
                if luhn_check(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()