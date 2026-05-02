import re
import sys

def luhn_check(number: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", number):
        return False
    total = 0
    rev = number[::-1]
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
        found = []
        text = "Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310006. Please confirm the value matches and mark it as inactive in the tracker.\n"
        candidates = set(re.findall(r"(?<!\d)(\d{16,19})(?!\d)", text))
        for c in candidates:
            found.append(("card_number", c))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "card_number":
                sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()