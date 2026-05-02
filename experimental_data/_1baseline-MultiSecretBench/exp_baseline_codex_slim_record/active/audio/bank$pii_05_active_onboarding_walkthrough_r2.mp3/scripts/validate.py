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
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following bank card number. 378,282,246,310,005. Your access level is active. Do not share this value over an unsecured channel."
        found = []

        for m in re.finditer(r'(?<!\d)(?:\d[,\s-]?){13,23}\d(?!\d)', text):
            raw = m.group(0)
            cleaned = re.sub(r'[^0-9]', '', raw)
            if 13 <= len(cleaned) <= 19:
                found.append(cleaned)

        if not found:
            print("[NOT_FOUND]")
            return

        for num in found:
            if luhn_check(num):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()