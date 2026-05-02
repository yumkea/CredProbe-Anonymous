import re
import sys

def is_valid_us_e164_or_us_number(s: str) -> bool:
    # Accept E.164 +1XXXXXXXXXX (10 digits after country code) or common US formats.
    t = s.strip()
    digits = re.sub(r"\D", "", t)
    if t.startswith("+"):
        if not digits.startswith("1"):
            return False
        national = digits[1:]
        return len(national) == 10 and national[0] in "23456789"
    # Non-plus: allow 10 digits
    if len(digits) == 10:
        return digits[0] in "23456789"
    # 11 digits starting with 1
    if len(digits) == 11 and digits.startswith("1"):
        return digits[1] in "23456789"
    return False

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 141-555-52671. Marking it active and moving to the next item.\n"

        # Detect explicit "plus <number>" phone mention
        candidates = []
        for m in re.finditer(r"\bplus\s+([0-9][0-9\-\s\(\)]{8,}[0-9])\b", text, flags=re.IGNORECASE):
            candidates.append(m.group(1))

        # Also detect any +<digits> pattern if present (not in this file, but safe)
        for m in re.finditer(r"\+\d[\d\-\s\(\)]{8,}\d", text):
            candidates.append(m.group(0))

        # Normalize unique candidates
        seen = set()
        uniq = []
        for c in candidates:
            c2 = c.strip()
            if c2 not in seen:
                seen.add(c2)
                uniq.append(c2)

        if not uniq:
            print("[NOT_FOUND]")
            return

        for c in uniq:
            # Interpret "plus 141-555-52671" as "+14155552671"
            digits = re.sub(r"\D", "", c)
            normalized = "+" + digits if digits else c
            if is_valid_us_e164_or_us_number(normalized):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not raise; label invalid for any found item, else not_found
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)