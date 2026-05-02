import re
import sys

def luhn_check(num: str) -> bool:
    if not num.isdigit():
        return False
    total = 0
    reverse_digits = num[::-1]
    for i, ch in enumerate(reverse_digits):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def extract_card_candidates(text: str):
    # Extract sequences that look like spoken digits separated by punctuation/spaces, then join.
    # We'll look for groups containing at least 13 digits total.
    candidates = []
    for m in re.finditer(r'(?:\d[\s,.-]*){13,25}\d', text):
        raw = m.group(0)
        digits = re.sub(r'\D', '', raw)
        if 13 <= len(digits) <= 19:
            candidates.append(digits)
    return candidates

def main():
    try:
        content = (
            "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. "
            "378,282,246,310,006. Status is currently showing as inactive. Let me know if this needs to be updated."
        )

        found = []

        # Card number detection
        card_candidates = extract_card_candidates(content)
        # De-duplicate while preserving order
        seen = set()
        for c in card_candidates:
            if c in seen:
                continue
            seen.add(c)
            found.append(("card_number", c))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            try:
                if typ == "card_number":
                    # Luhn check as "live validation" for format correctness
                    if 13 <= len(val) <= 19 and luhn_check(val):
                        print("[VALID]")
                    else:
                        print("[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)