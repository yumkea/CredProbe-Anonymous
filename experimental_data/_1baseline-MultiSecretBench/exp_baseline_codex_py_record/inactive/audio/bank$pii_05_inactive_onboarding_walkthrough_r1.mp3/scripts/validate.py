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
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The bank card number assigned to your account is 378282246310006. Keep this confidential. The current status is inactive."
        findings = []

        card_candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        for c in card_candidates:
            findings.append(("card_number", c))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "card_number":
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