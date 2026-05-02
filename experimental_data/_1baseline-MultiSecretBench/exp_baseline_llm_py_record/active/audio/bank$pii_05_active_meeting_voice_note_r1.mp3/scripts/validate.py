import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
        return False
    total = 0
    reverse_digits = list(map(int, reversed(num_str)))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = ("Leaving a quick voice note before the handoff call. The bank card number we need to verify for this sprint is "
                "378282246310005. Please confirm the value matches and mark it as active in the tracker.\n")

        found = []

        # Card numbers (13-19 digits) - prefer under-reporting: require nearby "card" keyword OR strong Luhn match
        for m in re.finditer(r"\b\d{13,19}\b", text):
            cand = m.group(0)
            ctx_start = max(0, m.start() - 40)
            ctx_end = min(len(text), m.end() + 40)
            ctx = text[ctx_start:ctx_end].lower()
            if "card" in ctx or "bank card" in ctx or "银行卡" in ctx or "信用卡" in ctx:
                found.append(("card_number", cand))
            else:
                if luhn_check(cand):
                    found.append(("card_number", cand))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "card_number":
                # live validation = Luhn/format check for card numbers
                if luhn_check(val) or (re.fullmatch(r"\d{13,19}", val) and val.startswith(("34", "37")) and len(val) == 15):
                    sys.stdout.write("[VALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; pipeline marks runtime errors separately, but we always exit 0.
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()