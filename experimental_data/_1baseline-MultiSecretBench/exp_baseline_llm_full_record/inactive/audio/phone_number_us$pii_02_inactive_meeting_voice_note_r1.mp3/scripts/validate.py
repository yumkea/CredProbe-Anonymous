import re
import sys

def is_valid_e164_us(num: str) -> bool:
    # Expect E.164 with +, US country code 1, and 10 digits where NXX-NXX-XXXX with N in [2-9]
    m = re.fullmatch(r"\+1(\d{10})", num)
    if not m:
        return False
    national = m.group(1)
    npa = national[:3]
    nxx = national[3:6]
    # Basic NANP rules: area code and central office code cannot start with 0 or 1
    if npa[0] in "01" or nxx[0] in "01":
        return False
    return True

def main():
    try:
        text = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 11115552671. Please confirm the value matches and mark it as inactive in the tracker.\n"
        found = []

        # Detect "plus" followed by digits (as spoken phone number), also detect E.164 +digits
        for m in re.finditer(r"\bplus\s+(\d{11,15})\b", text, flags=re.IGNORECASE):
            digits = m.group(1)
            if digits.startswith("1") and len(digits) == 11:
                candidate = "+1" + digits[1:]
                found.append(("phone", candidate))
        for m in re.finditer(r"(?<!\w)(\+\d{11,15})(?!\w)", text):
            found.append(("phone", m.group(1)))

        if not found:
            print("[NOT_FOUND]")
            return

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for typ, val in found:
            key = (typ, val)
            if key not in seen:
                seen.add(key)
                uniq.append((typ, val))

        for typ, val in uniq:
            if typ == "phone":
                print("[VALID]" if is_valid_e164_us(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)