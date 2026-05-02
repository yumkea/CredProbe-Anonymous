import re

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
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
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The bank card number assigned to your account is 378282246310005. Keep this confidential. The current status is active."
        found = []

        # Detect potential card numbers (13-19 digits, allowing spaces/hyphens)
        pattern = re.compile(r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)')
        for m in pattern.finditer(text):
            candidate = re.sub(r"[ -]", "", m.group(0))
            if candidate.isdigit() and 13 <= len(candidate) <= 19:
                found.append(candidate)

        if not found:
            print("[NOT_FOUND]")
            return

        for val in found:
            if luhn_check(val):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()