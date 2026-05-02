import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    total = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = "IT Help Desk. This is Alex. I am reading back the bank card number from the ticketing system. 378,282,246,310,006. Status is currently showing as inactive. Let me know if this needs to be updated."
        found = []

        card_candidates = re.findall(r'(?:\d[\s,.-]?){13,19}', text)
        for cand in card_candidates:
            num = re.sub(r'\D', '', cand)
            if 13 <= len(num) <= 19 and luhn_check(num):
                found.append(("card_number", num))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "card_number":
                print("[VALID]" if luhn_check(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()