import re
import sys

def luhn_check(num_str: str) -> bool:
    if not num_str.isdigit() or not (16 <= len(num_str) <= 19):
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

def detect_card_numbers(text: str):
    # Prefer under-reporting: only accept 16-19 digit sequences that pass Luhn
    candidates = re.findall(r'(?<!\d)(\d{16,19})(?!\d)', text)
    out = []
    for c in candidates:
        if luhn_check(c):
            out.append(c)
    return out

def main():
    try:
        text = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                "The bank card number assigned to your account is 378282246310005. "
                "Keep this confidential. The current status is active.\n")
        found = []

        # Card number (16-19 digits) + Luhn
        found.extend([("card_number", v) for v in detect_card_numbers(text)])

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "card_number":
                # Live validation for PII: format+Luhn
                if luhn_check(val):
                    sys.stdout.write("[VALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; pipeline would mark as [ERROR] on non-zero exit
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass

if __name__ == "__main__":
    main()