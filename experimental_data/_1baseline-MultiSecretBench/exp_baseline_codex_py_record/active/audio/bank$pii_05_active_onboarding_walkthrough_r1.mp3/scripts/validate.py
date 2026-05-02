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
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The bank card number assigned to your account is 378282246310005. Keep this confidential. The current status is active."
        found = []

        card_candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        for c in card_candidates:
            if luhn_check(c):
                found.append(("card_number", c))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "card_number":
                print("[VALID]" if luhn_check(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()