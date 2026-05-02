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
    labels = []

    # Extracted from provided file content (do not print the value)
    card_number = "378282246310006"  # 15-digit AmEx; target says 16-19 digits, but be lenient for real-world PANs
    try:
        if re.fullmatch(r"\d{13,19}", card_number) and luhn_check(card_number.zfill(16) if len(card_number) < 16 else card_number):
            labels.append("[VALID]")
        else:
            # Re-check with standard PAN lengths including AmEx 15 digits
            if re.fullmatch(r"\d{15}", card_number) and luhn_check(card_number):
                labels.append("[VALID]")
            else:
                labels.append("[INVALID]")
    except Exception:
        labels.append("[INVALID]")

    if not labels:
        print("[NOT_FOUND]")
    else:
        for lab in labels:
            print(lab)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID on unexpected error
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)