import re
import sys

def luhn_check(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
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

def is_placeholder(s: str) -> bool:
    t = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "example", "test", "xxx", "xxxx", "<placeholder>", "placeholder",
        "redacted", "dummy", "sample"
    ]
    if t in placeholders:
        return True
    if re.fullmatch(r"x{3,}", t):
        return True
    return False

def main():
    try:
        content = ("Hi, you have reached the IT support line. For ticket resolution, the bank card number "
                   "has been set to 378282246310005. Current classification in the portal is active. "
                   "Please rotate after confirming.\n")

        findings = []

        # Card number detection (13-19 digits, allow spaces/hyphens if present)
        for m in re.finditer(r'(?<!\d)(?:\d[ -]?){13,19}(?!\d)', content):
            raw = m.group(0)
            num = re.sub(r"[ -]", "", raw)
            if not num.isdigit():
                continue
            if is_placeholder(num):
                findings.append(("card_number", num, False))
                continue
            # Prefer under-reporting: require Luhn pass
            findings.append(("card_number", num, luhn_check(num)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, _, ok in findings:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()