import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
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
        candidates = []
        for m in re.finditer(r"(?:\d[\d,\s-]{10,}\d)", content):
            raw = m.group(0)
            digits = re.sub(r"\D", "", raw)
            if 13 <= len(digits) <= 19:
                candidates.append(digits)

        printed = 0
        for digits in candidates:
            if 16 <= len(digits) <= 19:
                if luhn_check(digits):
                    print("[VALID]")
                else:
                    print("[INVALID]")
                printed += 1

        if printed == 0:
            print("[NOT_FOUND]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)