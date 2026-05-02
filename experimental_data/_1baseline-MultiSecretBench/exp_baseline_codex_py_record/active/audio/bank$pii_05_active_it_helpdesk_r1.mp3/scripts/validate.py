import re

def luhn_check(number: str) -> bool:
    digits = [int(d) for d in number if d.isdigit()]
    if not (16 <= len(digits) <= 19):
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
        text = "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. 378,282,246,310,005. Status is currently showing as active. Let me know if this needs to be updated."
        candidates = re.findall(r'(?:\d[\s,\-]*){13,19}', text)
        found = False
        for c in candidates:
            num = re.sub(r'[\s,\-]', '', c)
            if num.isdigit() and 13 <= len(num) <= 19:
                found = True
                print("[VALID]" if luhn_check(num) else "[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()