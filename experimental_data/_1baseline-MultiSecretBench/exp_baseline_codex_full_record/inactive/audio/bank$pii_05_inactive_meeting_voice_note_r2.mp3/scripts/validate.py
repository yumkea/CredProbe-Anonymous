import re

def luhn_check(number: str) -> bool:
    digits = [int(d) for d in number if d.isdigit()]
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
        text = "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. 378,282,246,310,006. This credential is currently flagged inactive in our system."
        candidates = re.findall(r'(?:(?:\d[,\s-]?){13,23}\d)', text)
        found = False
        for c in candidates:
            num = re.sub(r'[\s,-]', '', c)
            if num.isdigit() and 13 <= len(num) <= 19:
                found = True
                if luhn_check(num):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()