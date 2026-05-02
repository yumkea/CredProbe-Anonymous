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

def validate_amex(num: str) -> bool:
    if not re.fullmatch(r"\d{15}", num):
        return False
    if not (num.startswith("34") or num.startswith("37")):
        return False
    return luhn_check(num)

def main():
    findings = []

    # Extracted from provided file content:
    card_number = "378282246310005"

    # Validate as card number (PII)
    try:
        if validate_amex(card_number):
            findings.append("[VALID]")
        else:
            findings.append("[INVALID]")
    except Exception:
        findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected errors.
        print("[INVALID]")
        sys.exit(0)