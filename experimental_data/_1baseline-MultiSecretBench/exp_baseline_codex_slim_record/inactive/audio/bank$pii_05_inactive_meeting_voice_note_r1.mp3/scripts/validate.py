import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not (16 <= len(digits) <= 19):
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
        text = "Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310006. Please confirm the value matches and mark it as inactive in the tracker."
        card_candidates = re.findall(r'\b(?:\d[ -]*?){13,19}\b', text)
        results = []
        for c in card_candidates:
            num = re.sub(r'[^0-9]', '', c)
            if 16 <= len(num) <= 19:
                results.append("[VALID]" if luhn_check(num) else "[INVALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()