import re
import sys

def luhn_check(num_str: str) -> bool:
    if not num_str.isdigit():
        return False
    total = 0
    parity = (len(num_str) - 2) % 2
    for i, ch in enumerate(num_str):
        d = ord(ch) - 48
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310005. Current classification in the portal is active. Please rotate after confirming.\n"
        found = []

        # Card numbers: detect 16-19 digits generally, plus allow Amex 15-digit explicitly
        candidates = set(re.findall(r'(?<!\d)(?:\d[ -]?){14,18}\d(?!\d)', text))
        # Normalize
        normalized = set(re.sub(r'[\s-]+', '', c) for c in candidates)

        # Also capture any standalone 15-digit sequence (e.g., Amex)
        normalized.update(re.findall(r'(?<!\d)\d{15}(?!\d)', text))

        # Validate card numbers: length 15-19 and Luhn
        for n in sorted(normalized):
            if 15 <= len(n) <= 19 and luhn_check(n):
                found.append(("card_number", n))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            # Redaction requirement: do not print values; only labels.
            if typ == "card_number":
                sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for this validation unit.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()