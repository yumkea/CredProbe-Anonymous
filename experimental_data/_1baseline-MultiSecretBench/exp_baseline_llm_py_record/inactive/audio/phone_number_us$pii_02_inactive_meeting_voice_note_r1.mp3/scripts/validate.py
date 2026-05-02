import re
import sys

def is_valid_us_e164(num: str) -> bool:
    # US country code +1 with NANP rules:
    # NPA (area code) and NXX (central office) cannot start with 0 or 1.
    m = re.fullmatch(r"\+1([2-9]\d{2})([2-9]\d{2})(\d{4})", num)
    return m is not None

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 11115552671. Please confirm the value matches and mark it as inactive in the tracker.\n"
        found = []

        # Detect phone numbers:
        # - E.164 with plus
        # - also handle "plus " followed by digits as spoken format
        for m in re.finditer(r"\+\d{8,15}", content):
            found.append(("phone", m.group(0)))

        for m in re.finditer(r"\bplus\s+(\d{8,15})\b", content, flags=re.IGNORECASE):
            found.append(("phone", "+" + m.group(1)))

        if not found:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for typ, val in found:
            if typ == "phone":
                if is_valid_us_e164(val):
                    sys.stdout.write("[VALID]\n")
                else:
                    sys.stdout.write("[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid validation
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()