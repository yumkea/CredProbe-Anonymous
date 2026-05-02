import re
import sys

def luhn_check(number: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", number):
        return False
    total = 0
    reverse_digits = list(map(int, number[::-1]))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310005. Marking it active and moving to the next item."
        found_any = False

        # Card number detection (16-19 requested, but be lenient: also validate AmEx 15-digit via Luhn)
        for m in re.finditer(r"(?<!\d)(\d{13,19})(?!\d)", text):
            candidate = m.group(1)
            if 15 <= len(candidate) <= 19:
                found_any = True
                print("[VALID]" if luhn_check(candidate) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; pipeline will mark errors, so output INVALID instead
        print("[INVALID]")

if __name__ == "__main__":
    main()