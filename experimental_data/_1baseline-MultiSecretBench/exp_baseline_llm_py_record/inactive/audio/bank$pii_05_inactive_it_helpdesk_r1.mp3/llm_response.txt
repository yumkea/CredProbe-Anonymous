import re
import sys

def luhn_check(num_str: str) -> bool:
    if not num_str.isdigit():
        return False
    total = 0
    rev = num_str[::-1]
    for i, ch in enumerate(rev):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. 378,282,246,310,006. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = []

        # Card number (allow separators like commas/spaces/hyphens)
        for m in re.finditer(r'(?<!\d)(?:\d[,\s-]?){13,23}\d(?!\d)', text):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 16 <= len(digits) <= 19:
                found.append(("card_number", digits))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "card_number":
                # Placeholder/obvious examples check
                if val in {"0000000000000000", "1111111111111111", "1234567812345678"}:
                    print("[INVALID]")
                else:
                    print("[VALID]" if luhn_check(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; on any exception print INVALID for detected items,
        # but since we can't know count reliably here, print one INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)