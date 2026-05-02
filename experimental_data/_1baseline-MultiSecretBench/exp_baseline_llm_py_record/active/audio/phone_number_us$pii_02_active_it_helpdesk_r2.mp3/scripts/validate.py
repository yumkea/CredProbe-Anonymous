import re
import sys

def validate_us_phone(text):
    # Detect patterns like: plus 141-555-52671 or +1 415-555-2671
    m = re.search(r'\b(?:plus|\+)\s*1[\s\-]*([2-9]\d{2})[\s\-]*(\d{3})[\s\-]*(\d{4})\b', text, re.IGNORECASE)
    if not m:
        return None
    area, exch, line = m.group(1), m.group(2), m.group(3)

    # Basic NANP plausibility checks
    if exch[0] in "01":
        return False
    if area == "555" and exch == "555":
        return False

    # Treat explicit 555-01xx as fictitious; allow other 555 blocks as often used for examples
    if exch == "555" and line.startswith("01"):
        return False

    return True

def main():
    try:
        content = ("Hi, you have reached the IT support line. For ticket resolution, the US phone number has been set to plus 141-555-52671. "
                   "Current classification in the portal is active. Please rotate after confirming.\n")

        results = []

        phone_ok = validate_us_phone(content)
        if phone_ok is True:
            results.append("[VALID]")
        elif phone_ok is False:
            results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()