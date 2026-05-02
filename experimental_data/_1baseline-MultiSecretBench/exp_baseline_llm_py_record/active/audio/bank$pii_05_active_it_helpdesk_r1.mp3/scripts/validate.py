import re
import sys

def luhn_check(number: str) -> bool:
    s = re.sub(r"\D", "", number)
    if not s or not (16 <= len(s) <= 19 or len(s) == 15):
        return False
    total = 0
    reverse_digits = list(map(int, s[::-1]))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = (
            "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. "
            "378,282,246,310,005. Status is currently showing as active. Let me know if this needs to be updated."
        )

        findings = []

        # Card number (lenient capture around digit groups with separators)
        for m in re.finditer(r"(?:\d[\d,\-\s]{11,}\d)", text):
            candidate = m.group(0)
            digits = re.sub(r"\D", "", candidate)
            if 13 <= len(digits) <= 19:
                findings.append(("card_number", digits))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "card_number":
                print("[VALID]" if luhn_check(value) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()