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
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The bank card number assigned to your account is 378282246310006. "
                   "Keep this confidential. The current status is inactive.")

        found_any = False
        # Detect likely card numbers (13-19 digits), allow spaces/hyphens; here it's contiguous.
        candidates = re.findall(r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)', content)
        for cand in candidates:
            digits = re.sub(r'[^0-9]', '', cand)
            if 13 <= len(digits) <= 19:
                found_any = True
                if luhn_check(digits):
                    print("[VALID]")
                else:
                    print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)