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
        content = (
            "Yesterday I validated the bank card number for staging. The value is 378282246310005. "
            "Which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        )

        findings = []

        # Card number: 16-19 digits + Luhn; also accept 15-digit (AmEx) with Luhn as a lenient PII detection.
        for m in re.finditer(r"(?<!\d)(\d{13,19})(?!\d)", content):
            digits = m.group(1)
            if len(digits) in (15, 16, 17, 18, 19):
                findings.append(("card_number", digits))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "card_number":
                # Live validation per spec for card numbers is Luhn check (format correctness).
                print("[VALID]" if luhn_check(value) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; on any internal error, mark as invalid for the affected run.
        print("[INVALID]")

if __name__ == "__main__":
    main()