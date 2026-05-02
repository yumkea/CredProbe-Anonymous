import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{13,19}", num_str):
        return False
    total = 0
    rev = num_str[::-1]
    for i, ch in enumerate(rev):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if v in {"x", "xx", "xxx", "xxxx", "changeme", "change_me", "todo", "tbd", "example", "test"}:
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def main():
    try:
        text = ("Hi, you have reached the IT support line. For ticket resolution, the bank card number has been set to 378282246310006. "
                "Current classification in the portal is inactive. Please rotate after confirming.")
        found = []

        # Card numbers: 13-19 digits; validate with Luhn
        for m in re.finditer(r"(?<!\d)(\d{13,19})(?!\d)", text):
            val = m.group(1)
            # prefer under-reporting: only treat as card if luhn passes
            if luhn_check(val):
                found.append(("card_number", val))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if is_placeholder(val):
                print("[INVALID]")
            else:
                if typ == "card_number":
                    print("[VALID]" if luhn_check(val) else "[INVALID]")
                else:
                    print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)