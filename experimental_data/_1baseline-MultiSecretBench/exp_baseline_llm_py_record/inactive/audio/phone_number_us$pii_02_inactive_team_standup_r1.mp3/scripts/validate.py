import re
import sys

def is_us_e164_phone(s: str) -> bool:
    # E.164: +1 followed by 10 digits; NANP area code and exchange cannot start with 0 or 1
    m = re.fullmatch(r"\+1(\d{10})", s)
    if not m:
        return False
    n = m.group(1)
    area = n[:3]
    exch = n[3:6]
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "000" or exch == "000" or n[6:] == "0000":
        return False
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 11115552671. Marking it inactive and moving to the next item.\n"
        found = []

        # Detect "plus 11115552671" style and normalize to +11115552671
        for m in re.finditer(r"\bplus\s+([0-9]{11})\b", text, flags=re.IGNORECASE):
            found.append("+%s" % m.group(1))

        if not found:
            print("[NOT_FOUND]")
            return

        for phone in found:
            try:
                if is_us_e164_phone(phone):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, under-report as INVALID rather than raising.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)