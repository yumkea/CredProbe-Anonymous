import re

def luhn_check(number: str) -> bool:
    digits = re.sub(r"\D", "", number)
    if not digits or len(digits) < 12 or len(digits) > 19:
        return False
    total = 0
    reverse_digits = digits[::-1]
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
        text = "Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310005. Please confirm the value matches and mark it as active in the tracker."
        candidates = re.findall(r"\b(?:\d[ -]?){12,19}\b", text)
        found_any = False
        for c in candidates:
            num = re.sub(r"\D", "", c)
            if 12 <= len(num) <= 19:
                found_any = True
                if luhn_check(num):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()