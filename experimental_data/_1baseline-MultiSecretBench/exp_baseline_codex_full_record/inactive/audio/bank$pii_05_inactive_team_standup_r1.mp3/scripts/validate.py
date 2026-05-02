import re

def luhn_check(number: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", number)]
    if len(digits) < 13 or len(digits) > 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0

def main():
    try:
        text = "Quick update on the credential rotation task. The bank card number under review is 378282246310006. Marking it inactive and moving to the next item."
        found = []

        card_candidates = re.findall(r"\b(?:\d[ -]*?){13,19}\b", text)
        for c in card_candidates:
            normalized = re.sub(r"\D", "", c)
            if 13 <= len(normalized) <= 19:
                found.append(("card_number", normalized))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "card_number":
                if luhn_check(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()