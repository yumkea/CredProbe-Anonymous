import re
import sys

def luhn_check(num: str) -> bool:
    if not num.isdigit():
        return False
    total = 0
    parity = len(num) % 2
    for i, ch in enumerate(num):
        d = ord(ch) - 48
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def extract_card_numbers(text: str):
    candidates = set()

    # sequences of digits with optional separators; require 16-19 digits total
    for m in re.finditer(r'(?<!\d)(?:\d[ -.,]?){15,22}\d(?!\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 16 <= len(digits) <= 19:
            candidates.add(digits)

    # also handle "378,282,246,310,005" style
    for m in re.finditer(r'(?<!\d)(?:\d{3}[, ]?){4,7}\d{3}(?!\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 16 <= len(digits) <= 19:
            candidates.add(digits)

    return sorted(candidates)

def main():
    text = (
        "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. "
        "378,282,246,310,005. Status is currently showing as active. Let me know if this needs to be updated."
    )

    found = []

    cards = extract_card_numbers(text)
    for c in cards:
        try:
            found.append(luhn_check(c))
        except Exception:
            found.append(False)

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for ok in found:
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid validation outcome
        sys.stdout.write("[INVALID]\n")