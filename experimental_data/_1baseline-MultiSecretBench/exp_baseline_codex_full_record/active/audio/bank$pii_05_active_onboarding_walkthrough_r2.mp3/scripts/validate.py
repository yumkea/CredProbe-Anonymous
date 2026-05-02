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
        candidates = re.findall(r'(?:(?:\d[\s,\-\.]*){13,19})', text)
        found = False
        for c in candidates:
            num = re.sub(r'\D', '', c)
            if 13 <= len(num) <= 19:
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