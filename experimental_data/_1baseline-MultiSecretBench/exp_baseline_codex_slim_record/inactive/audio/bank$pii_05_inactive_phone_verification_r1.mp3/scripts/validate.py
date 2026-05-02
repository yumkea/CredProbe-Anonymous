import re

def luhn_check(number: str) -> bool:
    if not number.isdigit() or not (16 <= len(number) <= 19):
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
        matches = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        results = []
        for m in matches:
            # Prefer under-reporting: only treat as card if in target range and Luhn-valid
            if 16 <= len(m) <= 19 and luhn_check(m):
                results.append("[VALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()