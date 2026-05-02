import re
import sys

def luhn_check(num: str) -> bool:
    digits = [int(c) for c in num if c.isdigit()]
    if not (16 <= len(digits) <= 19):
        return False
    s = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d2 = d * 2
            if d2 > 9:
                d2 -= 9
            s += d2
        else:
            s += d
    return s % 10 == 0

def main():
    try:
        text = "This is the Environment Access Guide. Pay attention to the credential details. Please note down the following bank card number. 378,282,246,310,005. Your access level is active. Do not share this value over an unsecured channel.\n"

        found = []

        # Card number detection: allow separators, require 15-19 digits total; validate with Luhn
        for m in re.finditer(r'(?<!\d)(?:\d[,\s-]?){14,18}\d(?!\d)', text):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 15 <= len(digits) <= 19:
                # Prefer under-reporting: require Luhn pass
                found.append(("card_number", digits))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, value in found:
            if kind == "card_number":
                sys.stdout.write("[VALID]\n" if luhn_check(value) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; do not output [ERROR]
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()