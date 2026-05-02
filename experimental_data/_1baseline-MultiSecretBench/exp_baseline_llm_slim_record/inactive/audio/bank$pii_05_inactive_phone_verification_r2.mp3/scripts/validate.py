import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
        return False
    total = 0
    reverse_digits = list(map(int, num_str[::-1]))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,006. Please confirm this matches your records. The account is currently inactive.\n"
        found = []

        # Detect card number spoken with commas/spaces (13-19 digits)
        m = re.search(r"\b(?:\d{1,3}(?:[,\s]\d{3}){3,6}|\d{13,19})\b", text)
        if m:
            raw = m.group(0)
            digits = re.sub(r"\D", "", raw)
            if 13 <= len(digits) <= 19:
                found.append(("card_number", digits))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "card_number":
                # Require 16-19 digits for bank card and Luhn pass
                if luhn_check(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not raise; output INVALID for any unexpected issue
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()