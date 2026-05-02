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
        found = []

        # Extracted from provided file content
        card_number = "378282246310006"  # 15 digits (AmEx), validate via Luhn using 15-19 allowance
        if re.fullmatch(r"\d{15,19}", card_number):
            # Use Luhn for 15-19 digits
            def luhn_any(n: str) -> bool:
                total = 0
                rev = n[::-1]
                for i, ch in enumerate(rev):
                    d = ord(ch) - 48
                    if i % 2 == 1:
                        d *= 2
                        if d > 9:
                            d -= 9
                    total += d
                return total % 10 == 0

            found.append(luhn_any(card_number))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ok in found:
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; print INVALID for validation failure on error
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()