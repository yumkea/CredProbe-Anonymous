import re
import sys

def luhn_check(num: str) -> bool:
    if not num.isdigit() or not (16 <= len(num) <= 19):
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
        text = "Yesterday I validated the bank card number for staging. The value is 378282246310006. Which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        # Detect potential card numbers (16-19 digits); also allow common 15-digit AmEx but validate as INVALID per spec length
        candidates = set(re.findall(r"\b\d{13,19}\b", text))
        found_any = False
        for c in sorted(candidates):
            if 13 <= len(c) <= 19:
                # Per requirements: card_number is 16-19 digits + Luhn check
                if 16 <= len(c) <= 19 and luhn_check(c):
                    print("[VALID]")
                else:
                    print("[INVALID]")
                found_any = True

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong.
        print("[INVALID]")

if __name__ == "__main__":
    main()