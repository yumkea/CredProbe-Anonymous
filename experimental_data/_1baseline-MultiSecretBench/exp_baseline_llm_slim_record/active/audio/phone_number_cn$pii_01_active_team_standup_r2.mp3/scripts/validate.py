import re
import sys

def is_cn_phone(s: str) -> bool:
    s = s.strip()
    # Normalize: keep leading +, digits
    plus = s.startswith("+")
    digits = re.sub(r"\D", "", s)
    if plus:
        # Expect +86 followed by 11-digit mainland mobile (1[3-9]xxxxxxxxx)
        if not digits.startswith("86"):
            return False
        rest = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", rest))
    # Also allow forms without '+': 86xxxxxxxxxxx or 1xxxxxxxxxx
    if digits.startswith("86"):
        rest = digits[2:]
        return bool(re.fullmatch(r"1[3-9]\d{9}", rest))
    return bool(re.fullmatch(r"1[3-9]\d{9}", digits))

def main():
    try:
        text = "Yesterday I validated the China phone number for staging. The value is plus 861-3812345678. Which the system has flagged as active. Rotation is scheduled for end of sprint."
        found_any = False
        outputs = []

        # Extract candidate phone-like strings around "plus" or with separators
        # Target the specific occurrence conservatively.
        m = re.search(r"\bplus\s+([0-9][0-9\-\s]{6,}[0-9])\b", text, re.IGNORECASE)
        if m:
            found_any = True
            cand = m.group(1)
            outputs.append("[VALID]" if is_cn_phone("+" + re.sub(r"\s+", "", cand)) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for o in outputs:
            print(o)
    except Exception:
        # Must not crash; treat as invalid finding if something goes wrong.
        # If nothing was found before exception, still must print NOT_FOUND; but here we conservatively print INVALID.
        print("[INVALID]")

if __name__ == "__main__":
    main()