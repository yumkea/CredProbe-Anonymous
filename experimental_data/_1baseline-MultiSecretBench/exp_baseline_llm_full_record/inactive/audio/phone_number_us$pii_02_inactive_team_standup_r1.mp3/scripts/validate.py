import re
import sys

def is_e164_phone(s: str) -> bool:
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
    return True

def is_us_e164(s: str) -> bool:
    s = s.strip()
    if not is_e164_phone(s):
        return False
    digits = s[1:]
    return len(digits) == 11 and digits.startswith("1")

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 11115552671. Marking it inactive and moving to the next item.\n"
        found = []

        # Detect "plus <digits>" phone pattern and treat as E.164 without '+'.
        for m in re.finditer(r"\bplus\s+(\d{8,15})\b", text, flags=re.IGNORECASE):
            digits = m.group(1)
            candidate = "+" + digits
            found.append(("phone", candidate))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone":
                # PII format validation: accept E.164 and classify as US if +1XXXXXXXXXX
                if is_us_e164(val) or is_e164_phone(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any unexpected runtime issue
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)