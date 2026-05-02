import re

def luhn_check(number: str) -> bool:
    if not number.isdigit() or not (16 <= len(number) <= 19):
        return False
    total = 0
    reverse_digits = number[::-1]
    for i, ch in enumerate(reverse_digits):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310005. Is that correct?"
        candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)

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