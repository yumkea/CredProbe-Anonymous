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
        content = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,006. Please confirm this matches your records. The account is currently inactive."
        # Extract digit groups separated by commas/spaces that could represent a card/bank number
        candidates = []
        for m in re.finditer(r'(?<!\d)(?:\d{1,4}(?:[,\s]\d{1,4}){2,10})(?!\d)', content):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 16 <= len(digits) <= 19:
                candidates.append(digits)

        if not candidates:
            print("[NOT_FOUND]")
            return

        for digits in candidates:
            # Card number validation via Luhn
            if luhn_check(digits):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)