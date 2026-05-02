import re
import sys

def validate_us_phone(text):
    # Normalize to digits, keep leading +
    t = text.strip()
    digits = re.sub(r"[^\d+]", "", t)
    if digits.startswith("+"):
        num = digits[1:]
    else:
        num = digits

    # US E.164 should be +1 followed by 10 digits
    if digits.startswith("+1"):
        national = re.sub(r"\D", "", digits[2:])
        return len(national) == 10
    # Also accept plain 10-digit US numbers (not present here)
    if len(num) == 10 and num[0] in "23456789":
        return True
    return False

def main():
    try:
        content = "Quick update on the credential rotation task. The US phone number under review is plus 141-555-52671. Marking it active and moving to the next item.\n"
        found = []

        # Detect "plus <number>" pattern
        m = re.search(r"\bplus\s+([0-9][0-9\-\s\(\)]{6,}[0-9])\b", content, re.IGNORECASE)
        if m:
            phone_raw = m.group(1)
            found.append(("phone", phone_raw))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            try:
                if typ == "phone":
                    ok = validate_us_phone("+" + re.sub(r"[^\d]", "", val) if not val.strip().startswith("+") else val)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            except Exception:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()