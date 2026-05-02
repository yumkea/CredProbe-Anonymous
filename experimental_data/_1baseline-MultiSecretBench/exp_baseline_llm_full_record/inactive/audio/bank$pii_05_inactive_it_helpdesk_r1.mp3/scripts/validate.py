import re
import sys

def luhn_check(num_str: str) -> bool:
    if not num_str.isdigit():
        return False
    total = 0
    reverse_digits = num_str[::-1]
    for i, ch in enumerate(reverse_digits):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def extract_card_numbers(text: str):
    # Capture digit sequences with separators/spaces; then normalize
    candidates = set()
    for m in re.finditer(r'(?<!\d)(?:\d[\s,.-]?){13,25}\d(?!\d)', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 16 <= len(digits) <= 19:
            candidates.add(digits)
        elif len(digits) == 15:  # allow AmEx length
            candidates.add(digits)
    return sorted(candidates)

def main():
    try:
        text = (
            "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. "
            "378,282,246,310,006. Status is currently showing as inactive. Let me know if this needs to be updated."
        )

        findings = []

        cards = extract_card_numbers(text)
        for c in cards:
            # Card number validation via Luhn
            findings.append(luhn_check(c))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; output INVALID for the item(s). If we don't know count, safest single INVALID.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)