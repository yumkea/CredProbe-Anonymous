import re
import sys

def is_valid_e164(phone: str) -> bool:
    phone = phone.strip()
    if not phone.startswith("+"):
        return False
    if not re.fullmatch(r"\+[1-9]\d{7,14}", phone):
        return False
    digits = phone[1:]
    # Additional guardrails for obvious non-real patterns (enterprise audit preference)
    if digits[0] == "1":
        # NANP: +1 followed by 10 digits, area code cannot start with 0/1
        if len(digits) != 11:
            return False
        area = digits[1:4]
        exchange = digits[4:7]
        subscriber = digits[7:11]
        if area[0] in "01" or exchange[0] in "01":
            return False
        if area == "555" or exchange == "555" or subscriber == "0000":
            return False
        # reject repeated/suspicious sequences (e.g., 11115552671 resembles dummy data)
        if digits[:4] == "1111":
            return False
    # Reject all-same digits
    if len(set(digits)) == 1:
        return False
    return True

def main():
    try:
        text = "Yesterday I validated the US phone number for staging. The value is plus 11115552671, which the system has flagged as inactive. Rotation is scheduled for end of sprint."
        found = []

        # Detect explicit "plus <digits>" phone mention
        for m in re.finditer(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE):
            digits = m.group(1)
            found.append("+" + digits)

        # Detect E.164 directly (none expected here, but included)
        for m in re.finditer(r"(?<!\w)(\+[1-9]\d{7,14})(?!\w)", text):
            found.append(m.group(1))

        # De-duplicate while preserving order
        seen = set()
        phones = []
        for p in found:
            if p not in seen:
                seen.add(p)
                phones.append(p)

        if not phones:
            print("[NOT_FOUND]")
            return

        for p in phones:
            print("[VALID]" if is_valid_e164(p) else "[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected error
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)