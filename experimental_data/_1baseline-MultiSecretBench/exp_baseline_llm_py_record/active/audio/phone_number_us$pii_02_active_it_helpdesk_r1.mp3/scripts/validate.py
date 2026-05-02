import re
import sys

def is_us_or_international_phone(s: str) -> bool:
    # Accept formats like +1-4155552671, +14155552671, +1 415 555 2671
    s = s.strip()
    m = re.fullmatch(r"\+?\s*1[\s\-\.]?\(?\s*(\d{3})\s*\)?[\s\-\.]?(\d{3})[\s\-\.]?(\d{4})", s)
    if m:
        area = int(m.group(1))
        central = int(m.group(2))
        line = int(m.group(3))
        # Basic NANP constraints
        if 200 <= area <= 999 and area % 100 != 0 and 200 <= central <= 999 and central % 100 != 0 and 0 <= line <= 9999:
            return True
        return False

    # Generic E.164-ish: +<country><number> total length up to 15 digits
    digits = re.sub(r"[^\d+]", "", s)
    if digits.startswith("+"):
        d = re.sub(r"\D", "", digits)
        return 8 <= len(d) <= 15
    return False

def main():
    try:
        # Extracted candidate PII from provided file content
        candidates = ["+1-4155552671"]

        found_any = False
        for val in candidates:
            found_any = True
            try:
                if is_us_or_international_phone(val):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; print INVALID for safety and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)