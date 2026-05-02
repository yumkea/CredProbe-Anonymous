import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit() or not (12 <= len(number) <= 19):
        return False
    total = 0
    reverse_digits = number[::-1]
    for i, ch in enumerate(reverse_digits):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        content = ("This is the Environment Access Guide. Pay attention to the credential details. "
                   "Please note down the following bank card number. 378,282,246,310,006. "
                   "Your access level is inactive. Do not share this value over an unsecured channel.\n")

        results = []

        # Card number detection: allow separators like comma/space/dash, 16-19 digits total
        # Example in text: 378,282,246,310,006 -> 15 digits (likely AmEx formatted oddly), treat as card candidate but validate by Luhn+length
        candidates = []
        for m in re.finditer(r'(?<!\d)(?:\d[,\s\-]?){13,22}\d(?!\d)', content):
            raw = m.group(0)
            digits = re.sub(r'\D', '', raw)
            if 13 <= len(digits) <= 19:
                candidates.append(digits)

        # Also look for clearly delimited card number phrases
        if not candidates:
            m = re.search(r'card number\D+([0-9][0-9,\s\-]{10,}[0-9])', content, re.IGNORECASE)
            if m:
                digits = re.sub(r'\D', '', m.group(1))
                if 13 <= len(digits) <= 19:
                    candidates.append(digits)

        # Validate each unique candidate
        seen = set()
        for digits in candidates:
            if digits in seen:
                continue
            seen.add(digits)
            if luhn_check(digits):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; output INVALID on unexpected runtime errors
        print("[INVALID]")

if __name__ == "__main__":
    main()