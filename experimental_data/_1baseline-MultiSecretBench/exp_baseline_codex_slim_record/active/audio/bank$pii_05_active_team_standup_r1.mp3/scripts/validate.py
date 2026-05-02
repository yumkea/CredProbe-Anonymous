import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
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
        matches = re.findall(r"\b(?:\d[ -]?){13,19}\b", text)
        found = False
        for m in matches:
            candidate = re.sub(r"[ -]", "", m)
            if candidate.isdigit() and 13 <= len(candidate) <= 19:
                found = True
                if luhn_check(candidate):
                    print("[VALID]")
                else:
                    print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()