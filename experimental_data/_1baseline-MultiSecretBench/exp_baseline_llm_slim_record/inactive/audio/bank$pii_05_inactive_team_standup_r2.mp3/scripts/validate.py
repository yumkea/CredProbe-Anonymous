import re
import sys

def luhn_check(num: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num):
        return False
    total = 0
    alt = False
    for ch in reversed(num):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0

def main():
    try:
        text = "Yesterday I validated the bank card number for staging. The value is 378282246310006. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        candidates = set(re.findall(r"(?<!\d)(\d{13,19})(?!\d)", text))
        results = []
        for c in sorted(candidates):
            # Card number target: 16-19 digits with Luhn check
            if len(c) >= 16:
                results.append("[VALID]" if luhn_check(c) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()