import re
import sys

def luhn_check(num_str: str) -> bool:
    digits = [int(c) for c in num_str if c.isdigit()]
    if not (16 <= len(digits) <= 19):
        return False
    s = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d2 = d * 2
            if d2 > 9:
                d2 -= 9
            s += d2
        else:
            s += d
    return s % 10 == 0

def main():
    try:
        text = ("Recording this memo for the team before I step out. Just to confirm the bank card number for the integration test. "
                "378,282,246,310,005. This credential is currently flagged active in our system.")
        found = []

        # Card number detection (allow separators)
        card_candidates = re.findall(r'(?<!\d)(?:\d[ -.,]?){13,25}\d(?!\d)', text)
        for cand in card_candidates:
            num = re.sub(r'\D', '', cand)
            if 14 <= len(num) <= 19:
                # Prefer under-reporting: require typical card length 16-19 OR Amex 15
                if len(num) not in (15, 16, 17, 18, 19):
                    continue
                found.append(("card_number", num))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "card_number":
                sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()