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
        text = "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. 378,282,246,310,006. Status is currently showing as inactive. Let me know if this needs to be updated."
        candidates = re.findall(r'(?:\d[,\s-]?){12,22}\d', text)
        found = 0
        for c in candidates:
            n = re.sub(r'[^0-9]', '', c)
            if 12 <= len(n) <= 19:
                found += 1
                if luhn_check(n):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        if found == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()