import re
import sys

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not digits or len(digits) < 12:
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
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310006. Is that correct?\n"
        found = []

        # Card number candidates (13-19 digits)
        for m in re.finditer(r'(?<!\d)(\d{13,19})(?!\d)', text):
            val = m.group(1)
            # avoid obvious repeated placeholders (e.g., all same digit)
            if len(set(val)) == 1:
                found.append(("card_number", val, False))
                continue
            found.append(("card_number", val, luhn_check(val)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for _, _, ok in found:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

    except Exception:
        # Must not crash; treat as invalid result if something goes wrong
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()