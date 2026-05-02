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
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following bank card number. 378,282,246,310,006. Your access level is inactive. Do not share this value over an unsecured channel."
        found = []

        for m in re.finditer(r'(?<!\d)(?:\d[,\s-]?){13,25}(?!\d)', text):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 13 <= len(digits) <= 19:
                found.append(("card_number", digits))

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