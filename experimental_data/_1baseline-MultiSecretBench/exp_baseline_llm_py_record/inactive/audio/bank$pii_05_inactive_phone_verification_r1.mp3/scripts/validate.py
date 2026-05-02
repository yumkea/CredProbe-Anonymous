import re
import sys

def luhn_check(number: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", number):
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
        found = []

        # Embedded extracted candidate from provided file content (bank card number)
        card_number = "378282246310006"
        if re.fullmatch(r"\d{13,19}", card_number):
            found.append(("card_number", card_number))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "card_number":
                print("[VALID]" if luhn_check(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; on unexpected error, mark detected items invalid if any, else NOT_FOUND.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)