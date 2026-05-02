import re

def luhn_check(number: str) -> bool:
    digits = [int(ch) for ch in number if ch.isdigit()]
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
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310006. Marking it inactive and moving to the next item."
        found = False

        card_candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        for c in card_candidates:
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