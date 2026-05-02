import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit() or not (13 <= len(number) <= 19):
        return False
    total = 0
    reverse_digits = number[::-1]
    for i, ch in enumerate(reverse_digits):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def extract_card_numbers(text: str):
    # Find sequences that could represent card numbers with separators
    candidates = []
    for m in re.finditer(r'(?:\d[\d\-\s,]{10,}\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 13 <= len(digits) <= 19:
            candidates.append(digits)
    # De-duplicate while preserving order
    seen = set()
    out = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    try:
        text = (
            "Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. "
            "378,282,246,310,006. This credential is currently flagged inactive in our system."
        )

        found_any = False
        card_numbers = extract_card_numbers(text)

        for cn in card_numbers:
            found_any = True
            if luhn_check(cn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat unexpected errors as invalid finding if any, else not found
        try:
            print("[NOT_FOUND]")
        except Exception:
            pass
    return 0

if __name__ == "__main__":
    sys.exit(main())