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
        text = "Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is 378282246310005. Please confirm the value matches and mark it as active in the tracker."
        card_candidates = re.findall(r"\b(?:\d[ -]*?){13,19}\b", text)
        results = []
        for cand in card_candidates:
            num = re.sub(r"[ -]", "", cand)
            if num.isdigit() and 13 <= len(num) <= 19:
                if luhn_check(num):
                    results.append("[VALID]")
                else:
                    results.append("[INVALID]")
        if results:
            for r in results:
                print(r)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()