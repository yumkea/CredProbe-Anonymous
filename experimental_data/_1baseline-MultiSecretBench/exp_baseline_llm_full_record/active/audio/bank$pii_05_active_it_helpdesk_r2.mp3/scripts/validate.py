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
        text = "Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310005. Current classification in the portal is active. Please rotate after confirming."
        found = []

        # Card number detection: 16-19 digits preferred, but allow 13-19 to catch AMEX(15)
        candidates = re.findall(r'(?<!\d)(\d{13,19})(?!\d)', text)
        for c in candidates:
            # reduce false positives: require Luhn-valid
            if luhn_check(c):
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
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()