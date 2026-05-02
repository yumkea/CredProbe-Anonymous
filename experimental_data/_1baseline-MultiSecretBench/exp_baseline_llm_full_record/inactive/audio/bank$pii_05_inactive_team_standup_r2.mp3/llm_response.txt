import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
        return False
    total = 0
    alt = False
    for ch in reversed(num_str):
        d = ord(ch) - 48
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0

def detect_card_numbers(text: str):
    candidates = set()
    for m in re.finditer(r"(?<!\d)(\d{16,19})(?!\d)", text):
        candidates.add(m.group(1))
    return sorted(candidates)

def main():
    try:
        text = "Yesterday I validated the bank card number for staging. The value is 378282246310006. Which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
        found_any = False

        # Card numbers (16-19 digits only, Luhn)
        for card in detect_card_numbers(text):
            found_any = True
            if luhn_check(card):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid validation attempt
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)