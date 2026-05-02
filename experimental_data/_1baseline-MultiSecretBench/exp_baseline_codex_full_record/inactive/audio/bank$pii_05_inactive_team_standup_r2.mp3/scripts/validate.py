import re

def luhn_check(number: str) -> bool:
    if not number.isdigit():
        return False
    digits = [int(d) for d in number]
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
        text = "Yesterday I validated the bank card number for staging. The value is 378282246310006. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        candidates = re.findall(r"\b\d{13,19}\b", text)
        found = False
        for c in candidates:
            found = True
            if luhn_check(c):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()