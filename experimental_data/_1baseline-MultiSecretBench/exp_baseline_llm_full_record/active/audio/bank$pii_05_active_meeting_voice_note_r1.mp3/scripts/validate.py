import re
import sys

def luhn_check(number: str) -> bool:
    if not number.isdigit():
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
        text = "Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310005. Please confirm the value matches and mark it as active in the tracker.\n"
        findings = []

        # Detect likely card numbers (16-19 digits typical; also include 15-digit AmEx)
        for m in re.finditer(r'(?<!\d)(\d{15,19})(?!\d)', text):
            candidate = m.group(1)
            # Under-reporting preference: only treat as card if it passes Luhn and is plausible length
            if 15 <= len(candidate) <= 19 and luhn_check(candidate):
                findings.append(("card_number", candidate))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        # Validate each finding (PII format check passed => VALID)
        for kind, val in findings:
            if kind == "card_number":
                sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")

    except Exception:
        # Must not raise; mark as invalid instead
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()