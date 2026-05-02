import re

def luhn_check(number: str) -> bool:
    digits = [int(d) for d in number if d.isdigit()]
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
        text = "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. 378,282,246,310,005. This credential is currently flagged active in our system."
        found = False

        candidates = re.findall(r'(?:\d[,\s-]?){13,25}\d', text)
        for c in candidates:
            normalized = re.sub(r'[^0-9]', '', c)
            if luhn_check(normalized):
                print("[VALID]")
                found = True

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()