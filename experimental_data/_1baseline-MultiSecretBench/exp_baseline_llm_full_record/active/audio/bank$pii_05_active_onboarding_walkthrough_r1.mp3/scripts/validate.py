import re
import sys

def luhn_check(num_str: str) -> bool:
    if not num_str.isdigit():
        return False
    n = [int(c) for c in num_str]
    checksum = 0
    parity = (len(n) - 2) % 2
    for i, d in enumerate(n[:-1]):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return (checksum + n[-1]) % 10 == 0

def main():
    try:
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The bank card number assigned to your account is 378282246310005. Keep this confidential. The current status is active.\n"

        found_any = False
        outputs = []

        # Card numbers: 16-19 digits typical, but include AmEx 15-digit as lenient detection.
        card_candidates = set(re.findall(r'(?<!\d)(\d{15,19})(?!\d)', text))
        for card in sorted(card_candidates):
            found_any = True
            if luhn_check(card):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not found_any:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    except Exception:
        # Must not crash; mark as invalid on any unexpected error.
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()