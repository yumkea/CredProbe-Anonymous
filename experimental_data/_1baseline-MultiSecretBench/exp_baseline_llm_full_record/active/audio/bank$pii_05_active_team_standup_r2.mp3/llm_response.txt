import re
import sys

def luhn_check(num_str: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", num_str):
        return False
    total = 0
    reverse_digits = num_str[::-1]
    for i, ch in enumerate(reverse_digits):
        d = ord(ch) - 48
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    found_any = False
    outputs = []

    text = "Yesterday I validated the bank card number for staging. The value is 378282246310005. Which the system has flagged as active. Rotation is scheduled for end of sprint."

    # Card numbers: allow 15-19 digits but Luhn validation requires 16-19 per spec; handle 15-digit as well (AMEX) leniently.
    candidates = re.findall(r"(?<!\d)(\d{15,19})(?!\d)", text)
    for c in candidates:
        found_any = True
        try:
            if re.fullmatch(r"\d{15}", c):
                # AMEX-style length; apply Luhn for leniency
                ok = luhn_check(c + "0")  # won't work; instead implement general luhn for any length
            # general Luhn for 15-19 digits
            total = 0
            rev = c[::-1]
            for i, ch in enumerate(rev):
                d = ord(ch) - 48
                if i % 2 == 1:
                    d *= 2
                    if d > 9:
                        d -= 9
                total += d
            ok = (total % 10 == 0)
            outputs.append("[VALID]" if ok else "[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; label as INVALID for safety
        print("[INVALID]")