import re
import sys

def is_us_phone(s: str) -> bool:
    # Accept formats like +1-111-555-2671, +1 111 555 2671, (111) 555-2671, 111-555-2671
    s2 = s.strip()
    m = re.fullmatch(r"\+?1[\s\-\.]?\(?(\d{3})\)?[\s\-\.]?(\d{3})[\s\-\.]?(\d{4})", s2)
    if not m:
        return False
    area, exch, line = m.group(1), m.group(2), m.group(3)
    # Basic NANP sanity: area/exchange cannot start with 0/1
    if area[0] in "01" or exch[0] in "01":
        return False
    # Reject all-zero groups
    if area == "000" or exch == "000" or line == "0000":
        return False
    return True

def main():
    found = []

    text = "Verification Officer. As part of our security check, I will read back the U.S. phone number. Plus 1-111-555-2671. Please confirm this matches your records. The account is currently inactive.\n"

    # Extract candidate phone patterns; then normalize to check
    candidates = set()
    for m in re.finditer(r"(?:\+?1[\s\-\.]?)?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}", text):
        candidates.add(m.group(0))

    for c in sorted(candidates):
        # Normalize like "Plus 1-..." not included by regex; check raw candidate
        found.append(("phone", c))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "phone":
                print("[VALID]" if is_us_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; if something unexpected happens, output invalid for at least one item
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)