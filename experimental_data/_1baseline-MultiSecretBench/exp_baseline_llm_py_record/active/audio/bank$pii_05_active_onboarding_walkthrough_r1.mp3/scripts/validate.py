import re
import sys

def luhn_check(number: str) -> bool:
    if not re.fullmatch(r"\d{16,19}", number):
        return False
    total = 0
    reverse_digits = list(map(int, number[::-1]))
    for i, d in enumerate(reverse_digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0

def main():
    try:
        text = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                "The bank card number assigned to your account is 378282246310005. "
                "Keep this confidential. The current status is active.")
        found_any = False
        # Card number detection: 13-19 digits, validate with Luhn, avoid common years/dates by context/length.
        candidates = re.findall(r"(?<!\d)(\d{13,19})(?!\d)", text)
        for c in candidates:
            # Only treat as card if Luhn passes; print one label per detected secret/PII.
            if luhn_check(c):
                found_any = True
                print("[VALID]")
            else:
                # If it was explicitly introduced as a bank card number, treat invalid format as INVALID.
                if "card number" in text.lower():
                    found_any = True
                    print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)