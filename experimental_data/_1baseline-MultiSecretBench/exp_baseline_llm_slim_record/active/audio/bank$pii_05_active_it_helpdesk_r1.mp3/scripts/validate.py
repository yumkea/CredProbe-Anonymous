import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", num_str):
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

def extract_card_numbers(text: str):
    candidates = []
    for m in re.finditer(r"(?:\d[,\s-]?){13,30}\d", text):
        raw = m.group(0)
        digits = re.sub(r"\D", "", raw)
        if 13 <= len(digits) <= 19:
            candidates.append(digits)
    out = []
    seen = set()
    for c in candidates:
        if c not in seen:
            seen.add(c)
            out.append(c)
    return out

def main():
    try:
        content = (
            "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. "
            "378,282,246,310,005. Status is currently showing as active. Let me know if this needs to be updated."
        )

        findings = []

        cards = extract_card_numbers(content)
        for card in cards:
            findings.append(("card_number", card))

        if not findings:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for ftype, val in findings:
            try:
                if ftype == "card_number":
                    sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()