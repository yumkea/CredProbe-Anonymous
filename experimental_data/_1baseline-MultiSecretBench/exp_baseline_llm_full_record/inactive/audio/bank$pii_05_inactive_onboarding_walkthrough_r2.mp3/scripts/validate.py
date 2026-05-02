import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit():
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
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following bank card number. 378,282,246,310,006. Your access level is inactive. Do not share this value over an unsecured channel."
        candidates = []
        for m in re.finditer(r'\b(?:\d[ -_,.]*){13,23}\b', text):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 16 <= len(digits) <= 19:
                candidates.append(digits)

        if not candidates:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for digits in candidates:
            sys.stdout.write("[VALID]\n" if luhn_check(digits) else "[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()