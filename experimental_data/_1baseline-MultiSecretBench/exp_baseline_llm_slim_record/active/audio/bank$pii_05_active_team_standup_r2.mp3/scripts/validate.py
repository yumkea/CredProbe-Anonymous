import re
import sys

def luhn_check(num: str) -> bool:
    if not num.isdigit() or not (13 <= len(num) <= 19):
        return False
    total = 0
    reverse_digits = list(map(int, reversed(num)))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def detect_card_numbers(text: str):
    candidates = set()
    for m in re.finditer(r'(?<!\d)(\d{13,19})(?!\d)', text):
        candidates.add(m.group(1))
    return sorted(candidates)

def main():
    try:
        content = (
            "Yesterday I validated the bank card number for staging. The value is 378282246310005. "
            "Which the system has flagged as active. Rotation is scheduled for end of sprint.\n"
        )

        card_numbers = detect_card_numbers(content)

        findings = []
        for cn in card_numbers:
            findings.append(("card_number", cn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, val in findings:
            if ftype == "card_number":
                print("[VALID]" if luhn_check(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)