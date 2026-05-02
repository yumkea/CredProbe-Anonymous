import re
import sys

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13:
        return False
    checksum = 0
    parity = (len(digits) - 2) % 2
    for i, d in enumerate(digits[:-1]):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return (10 - (checksum % 10)) % 10 == digits[-1]

def is_plausible_card(num: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num):
        return False
    return luhn_check(num)

def main():
    try:
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310006. Marking it inactive and moving to the next item.\n"
        found_results = []

        # Card numbers: prefer under-reporting; require 16-19 digits + Luhn
        candidates = set(re.findall(r"(?<!\d)(\d{13,19})(?!\d)", text))
        for c in sorted(candidates):
            if is_plausible_card(c):
                found_results.append("[VALID]")
            else:
                # If it looks like a card candidate but fails Luhn/length rule, treat as invalid PII format
                found_results.append("[INVALID]")

        if not found_results:
            print("[NOT_FOUND]")
        else:
            for r in found_results:
                print(r)

    except Exception:
        # Must not crash; print INVALID on any runtime issue
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)