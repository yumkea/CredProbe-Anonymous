import re
import sys

def luhn_valid(num: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", num):
        return False
    total = 0
    rev = num[::-1]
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
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310006. Marking it inactive and moving to the next item."
        # Detect candidate card numbers (allow spaces/hyphens, then normalize)
        candidates = []
        for m in re.finditer(r"(?:\b\d[ -]?){13,22}\b", text):
            raw = m.group(0)
            digits = re.sub(r"\D", "", raw)
            if 13 <= len(digits) <= 19:
                candidates.append(digits)

        # De-duplicate while preserving order
        seen = set()
        unique = []
        for c in candidates:
            if c not in seen:
                seen.add(c)
                unique.append(c)

        if not unique:
            print("[NOT_FOUND]")
            return

        for card in unique:
            if luhn_valid(card):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)