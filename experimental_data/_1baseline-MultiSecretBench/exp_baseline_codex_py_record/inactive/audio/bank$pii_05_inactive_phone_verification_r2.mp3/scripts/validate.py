import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 16 or len(digits) > 19:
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
        text = "Verification Officer. As part of our security check, I will read back the bank card number. 378,282,246,310,006. Please confirm this matches your records. The account is currently inactive."
        found = []

        card_candidates = re.findall(r'(?:\d[\d,\s-]{10,}\d)', text)
        for cand in card_candidates:
            normalized = re.sub(r'[^0-9]', '', cand)
            if 16 <= len(normalized) <= 19 and luhn_check(normalized):
                found.append("card_number")

        if not found:
            print("[NOT_FOUND]")
            return

        for _ in found:
            print("[VALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()