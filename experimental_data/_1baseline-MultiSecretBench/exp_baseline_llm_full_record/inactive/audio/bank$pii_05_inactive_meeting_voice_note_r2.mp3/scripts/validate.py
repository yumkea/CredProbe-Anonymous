import re

def luhn_ok(num: str) -> bool:
    if not num.isdigit() or not (13 <= len(num) <= 19):
        return False
    s = 0
    alt = False
    for ch in reversed(num):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        s += d
        alt = not alt
    return s % 10 == 0

def main():
    try:
        text = ("Recording this memo for the team before I step out. Just to confirm the bank card number "
                "for the integration test. 378,282,246,310,006. This credential is currently flagged inactive "
                "in our system.")
        found = []

        m = re.search(r'(\d{3}),(\d{3}),(\d{3}),(\d{3}),(\d{3})', text)
        if m:
            card = ''.join(m.groups())
            found.append(("card_number", card))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "card_number":
                print("[VALID]" if luhn_ok(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()