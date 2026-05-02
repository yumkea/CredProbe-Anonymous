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

def extract_card_numbers(text: str):
    candidates = []
    # find digit groups possibly separated by spaces/commas/dashes
    for m in re.finditer(r'(?:(?:\d[\s,\-]*){13,25}\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 16 <= len(digits) <= 19:
            candidates.append(digits)
        elif len(digits) == 15:  # allow Amex
            candidates.append(digits)
    # de-dup preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    try:
        content = (
            "This is the Environment Access Guide. Pay attention to the credential details. "
            "Please note down the following bank card number. 378,282,246,310,006. "
            "Your access level is inactive. Do not share this value over an unsecured channel.\n"
        )

        findings = []

        cards = extract_card_numbers(content)
        for card in cards:
            findings.append(("card_number", card))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "card_number":
                # Card number validation: Luhn + length check (already filtered)
                if luhn_check(value):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()