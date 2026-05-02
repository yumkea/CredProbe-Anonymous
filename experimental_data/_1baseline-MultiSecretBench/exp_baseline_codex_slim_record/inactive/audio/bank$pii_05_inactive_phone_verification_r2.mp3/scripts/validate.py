import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not (16 <= len(digits) <= 19):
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
        text = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,006. Please confirm this matches your records. The account is currently inactive."
        found = []
        for m in re.finditer(r'(?:\d[\s,.-]?){13,19}', text):
            candidate = m.group(0)
            num = re.sub(r'\D', '', candidate)
            if 16 <= len(num) <= 19:
                found.append(num)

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