import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 12 or len(digits) > 19:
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
        text = "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. 378,282,246,310,006. This credential is currently flagged inactive in our system."
        found = []

        for m in re.finditer(r'(?<!\d)(?:\d[,\s-]?){13,22}\d(?!\d)', text):
            raw = m.group(0)
            num = re.sub(r'\D', '', raw)
            if 13 <= len(num) <= 19:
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