import re
import sys

def luhn_check(num_str: str) -> bool:
    digits = [int(c) for c in num_str if c.isdigit()]
    if len(digits) < 12:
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
        text = ("Verification Officer. As part of our security check, I will read back the bank card number. "
                "378,282,246,310,005. Please confirm this matches your records. The account is currently active.\n")
        found = []

        m = re.search(r'\b(\d[\d,\s]{10,}\d)\b', text)
        if m:
            raw = m.group(1)
            digits = re.sub(r'\D', '', raw)
            if 16 <= len(digits) <= 19:
                found.append(("card_number", digits))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for kind, val in found:
            if kind == "card_number":
                if luhn_check(val):
                    sys.stdout.write("[VALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()