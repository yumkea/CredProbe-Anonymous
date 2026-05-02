import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not (16 <= len(digits) <= 19):
        return False
    s = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        s += d
    return s % 10 == 0

def main():
    try:
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310005. Marking it active and moving to the next item."
        found = []

        for m in re.finditer(r'\b\d{13,19}\b', text):
            candidate = m.group(0)
            if luhn_check(candidate):
                found.append("[VALID]")
            else:
                found.append("[INVALID]")

        if found:
            for label in found:
                print(label)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()