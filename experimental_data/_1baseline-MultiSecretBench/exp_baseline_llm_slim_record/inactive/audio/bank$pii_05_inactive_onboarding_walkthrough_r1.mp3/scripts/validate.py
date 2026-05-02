import re
import sys

def luhn_check(num: str) -> bool:
    if not re.fullmatch(r"\d{12,19}", num):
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
    findings = []

    # Embedded extracted value from provided file content
    card_number = "378282246310006"  # do not print

    # Detect: card number (explicitly mentioned) with Luhn validation
    try:
        if luhn_check(card_number):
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
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)