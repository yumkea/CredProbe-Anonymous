import re
import sys

def is_valid_e164(s: str) -> bool:
    s = s.strip()
    if not s.startswith("+"):
        return False
    digits = s[1:]
    if not digits.isdigit():
        return False
    if not (8 <= len(digits) <= 15):
        return False
    if digits[0] == "0":
        return False
    # US/Canada country code 1: NANP numbers are +1 followed by 10 digits
    if digits.startswith("1"):
        if len(digits) != 11:
            return False
        n = digits[1:]
        # NANP: area code and exchange code cannot start with 0 or 1
        if n[0] in "01" or n[3] in "01":
            return False
        return True
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 11115552671. Marking it inactive and moving to the next item.\n"
        found = []

        # Detect "plus <digits>" likely intended as +<digits>
        for m in re.finditer(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE):
            found.append("+" + m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            print("[VALID]" if is_valid_e164(phone) else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid result
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)