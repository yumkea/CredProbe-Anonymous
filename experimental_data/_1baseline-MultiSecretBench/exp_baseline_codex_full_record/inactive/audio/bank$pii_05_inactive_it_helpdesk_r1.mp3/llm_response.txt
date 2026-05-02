import re

def luhn_check(number: str) -> bool:
    digits = [int(d) for d in number if d.isdigit()]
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
        text = "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. 378,282,246,310,006. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = []

        card_candidates = re.findall(r'(?:(?:\d[\s,\-]*){13,19})', text)
        for c in card_candidates:
            num = re.sub(r'\D', '', c)
            if 13 <= len(num) <= 19:
                found.append(("card_number", num))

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