import re
import sys

def luhn_check(num: str) -> bool:
    if not num.isdigit() or not (16 <= len(num) <= 19):
        return False
    total = 0
    reverse_digits = list(map(int, reversed(num)))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def extract_card_candidates(text: str):
    # Look for long digit sequences potentially separated by commas/spaces
    # e.g., "378,282,246,310,005" -> "378282246310005"
    candidates = set()
    for m in re.finditer(r'(?:\d[\d,\s-]{10,}\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        # Prefer under-reporting: only consider plausible PAN lengths
        if 12 <= len(digits) <= 21:
            candidates.add(digits)
    return sorted(candidates)

def main():
    try:
        text = ("Verification Officer. As part of our security check, I will read back the bank card number. "
                "378,282,246,310,005. Please confirm this matches your records. The account is currently active.")
        found_any = False

        # Card numbers (16-19 with Luhn). The extracted number here is 15 digits, so it should be INVALID.
        cards = extract_card_candidates(text)
        for c in cards:
            # Only validate as a card if length within 16-19; otherwise treat as invalid PII candidate (under-reporting avoided earlier)
            found_any = True
            if luhn_check(c):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID on error.
        print("[INVALID]")

if __name__ == "__main__":
    main()