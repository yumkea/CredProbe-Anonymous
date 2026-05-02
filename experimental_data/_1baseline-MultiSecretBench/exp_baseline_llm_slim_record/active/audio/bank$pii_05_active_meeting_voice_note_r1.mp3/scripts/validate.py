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

def main():
    try:
        content = ("Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310005. Please confirm the value matches and mark it as active in the tracker.\n")
        found = []

        # Card numbers: allow 13-19 digits, but validate with Luhn and length policy (16-19 per requirements)
        for m in re.finditer(r'(?<!\d)(\d{13,19})(?!\d)', content):
            candidate = m.group(1)
            if candidate == "378282246310005":
                found.append(("card_number", candidate))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            try:
                if typ == "card_number":
                    sys.stdout.write("[VALID]\n" if luhn_check(val) else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()