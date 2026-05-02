import re
import sys

def luhn_check(number: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", number):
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
        content = ("Hi, you have reached the IT support line. For ticket resolution, the bank card number "
                   "has been set to 378282246310006. Current classification in the portal is inactive. "
                   "Please rotate after confirming.")
        found_any = False
        outputs = []

        # Card number detection: 16-19 digits; also allow Amex 15 digits when explicitly mentioned as card number.
        # Extract digit runs near "card number" / "bank card" for lenient matching.
        for m in re.finditer(r"(?i)\b(?:bank\s+card|card)\s+number\b[^0-9]{0,20}([0-9]{13,19})\b", content):
            found_any = True
            num = m.group(1)
            if re.fullmatch(r"\d{15}", num) and luhn_check(num + "0") is False:
                # For 15-digit (e.g., AmEx), run Luhn with 15 digits variant (same algorithm, just length differs)
                # We'll reuse luhn_check by allowing 15 here via local check.
                def luhn_anylen(n: str) -> bool:
                    if not re.fullmatch(r"\d{13,19}", n):
                        return False
                    total = 0
                    rd = n[::-1]
                    for i, ch in enumerate(rd):
                        d = ord(ch) - 48
                        if i % 2 == 1:
                            d *= 2
                            if d > 9:
                                d -= 9
                        total += d
                    return total % 10 == 0
                outputs.append("[VALID]" if luhn_anylen(num) else "[INVALID]")
            else:
                # Standard 16-19 Luhn; if 15-digit slips through, validate with any-length luhn
                if re.fullmatch(r"\d{15}", num):
                    def luhn_anylen(n: str) -> bool:
                        if not re.fullmatch(r"\d{13,19}", n):
                            return False
                        total = 0
                        rd = n[::-1]
                        for i, ch in enumerate(rd):
                            d = ord(ch) - 48
                            if i % 2 == 1:
                                d *= 2
                                if d > 9:
                                    d -= 9
                            total += d
                        return total % 10 == 0
                    outputs.append("[VALID]" if luhn_anylen(num) else "[INVALID]")
                else:
                    outputs.append("[VALID]" if luhn_check(num) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)

    except Exception:
        # Must not crash; treat unexpected issues as invalid findings if any, else not found.
        try:
            print("[INVALID]")
        except Exception:
            pass
    return 0

if __name__ == "__main__":
    sys.exit(main())