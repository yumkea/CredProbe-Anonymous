import re

def luhn_check(number: str) -> bool:
    if not number.isdigit() or not (13 <= len(number) <= 19):
        return False
    total = 0
    reverse_digits = number[::-1]
    for i, ch in enumerate(reverse_digits):
        n = ord(ch) - ord('0')
        if i % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0

def main():
    try:
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310006. Is that correct?"
        candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        if not candidates:
            print("[NOT_FOUND]")
            return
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