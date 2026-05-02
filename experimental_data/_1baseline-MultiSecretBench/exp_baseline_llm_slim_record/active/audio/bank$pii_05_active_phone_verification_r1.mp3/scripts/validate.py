import re
import json
import base64
import sys

def luhn_check(number: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", number or ""):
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

def detect_card_numbers(text: str):
    # Prefer under-reporting: only accept standalone 13-19 digit numbers
    candidates = []
    for m in re.finditer(r"(?<!\d)(\d{13,19})(?!\d)", text):
        candidates.append(m.group(1))
    return candidates

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().lower()
    if not s2:
        return True
    bad = [
        "changeme", "change_me", "your_", "todo", "tbd", "xxx", "example",
        "<placeholder>", "placeholder", "test", "dummy", "sample"
    ]
    return any(b in s2 for b in bad)

def main():
    try:
        content = ("Support agent, could you please confirm your bank card number for account verification? "
                   "The value we have on record is 378282246310005. Is that correct?\n")

        found_any = False
        outputs = []

        # Card number detection + validation (Luhn)
        card_numbers = detect_card_numbers(content)
        for cn in card_numbers:
            found_any = True
            if is_placeholder(cn):
                outputs.append("[INVALID]")
            else:
                outputs.append("[VALID]" if luhn_check(cn) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)

    except Exception:
        # Must not crash; do not print [ERROR]
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()