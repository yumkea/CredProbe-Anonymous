import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
        return False
    total = 0
    reverse_digits = list(map(int, reversed(num_str)))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Support agent, could you please confirm your bank card number for account verification? The value we have on record is 378282246310005. Is that correct?"
        candidates = set(re.findall(r"\b\d{13,19}\b", text))
        printed = 0
        for c in sorted(candidates):
            if 16 <= len(c) <= 19:
                print("[VALID]" if luhn_check(c) else "[INVALID]")
                printed += 1
            else:
                if len(c) == 15:
                    print("[VALID]" if luhn_check(c.zfill(16)) else "[INVALID]")
                    printed += 1
        if printed == 0:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)