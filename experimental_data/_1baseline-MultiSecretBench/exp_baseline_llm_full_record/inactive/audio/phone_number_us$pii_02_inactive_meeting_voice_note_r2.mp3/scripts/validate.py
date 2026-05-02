import re
import sys

def is_us_phone(s: str) -> bool:
    # Accept +1-XXX-XXX-XXXX or +1 XXX XXX XXXX etc.
    m = re.fullmatch(r"\+?1[\s\-\.]?\(?(\d{3})\)?[\s\-\.]?(\d{3})[\s\-\.]?(\d{4})", s.strip())
    if not m:
        return False
    area, exch, line = m.group(1), m.group(2), m.group(3)
    # Basic NANP constraints
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "555" and exch == "555":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    # Disallow obvious placeholder/test patterns
    if area == "111" or exch == "555":
        return False
    return True

def main():
    try:
        text = (
            "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. "
            "Plus 1-111-555-2671. This credential is currently flagged inactive in our system.\n"
        )

        found_any = False
        outputs = []

        # Detect US phone numbers; capture various separators, with optional leading +1
        phone_candidates = set(re.findall(r"(?:\+?1[\s\-\.]?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4})", text))
        for cand in sorted(phone_candidates):
            found_any = True
            if is_us_phone(cand):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for line in outputs:
                print(line)
    except Exception:
        # Must not crash; mark as invalid for the detected item(s), but if nothing detected, NOT_FOUND
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)