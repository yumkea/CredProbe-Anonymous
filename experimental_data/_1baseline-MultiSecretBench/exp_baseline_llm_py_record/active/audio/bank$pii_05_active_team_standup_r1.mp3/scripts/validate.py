import re
import sys

def luhn_check(num_str: str) -> bool:
    digits = [int(c) for c in num_str if c.isdigit()]
    if len(digits) < 12:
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
        content = "Quick update on the credential rotation task. The bank card number under review is 378282246310005. Marking it active and moving to the next item.\n"
        found_any = False
        outputs = []

        # Card number candidates (13-19 digits), allow punctuation/spaces
        candidates = re.findall(r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)', content)
        for cand in candidates:
            digits = re.sub(r'\D', '', cand)
            if not (13 <= len(digits) <= 19):
                continue
            found_any = True
            if luhn_check(digits):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; print INVALID on any error
        print("[INVALID]")

if __name__ == "__main__":
    main()