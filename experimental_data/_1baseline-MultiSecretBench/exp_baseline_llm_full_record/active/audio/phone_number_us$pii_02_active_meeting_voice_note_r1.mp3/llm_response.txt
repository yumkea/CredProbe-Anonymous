import re
import sys

def validate_us_phone(text: str) -> bool:
    # Extract digits; allow punctuation/spaces and optional leading plus
    digits = re.sub(r"[^\d]", "", text)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[0:3]
    exch = digits[3:6]
    line = digits[6:10]
    # NANP rules (basic): area/exchange cannot start with 0 or 1
    if area[0] in "01" or exch[0] in "01":
        return False
    # Common obvious invalids
    if digits == "0000000000":
        return False
    # Specifically detect 555 with 01xx reserved; many 555 numbers are fictional but still structurally valid.
    return True

def main():
    try:
        content = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 141-555-52671. Please confirm the value matches and mark it as active in the tracker.\n"
        found = []

        # US/international phone detection (lenient)
        phone_candidates = []
        for m in re.finditer(r"(?:\bplus\b\s*)?\+?\s*\d[\d\-\s\(\)]{7,}\d", content, flags=re.IGNORECASE):
            s = m.group(0).strip()
            # Prefer under-reporting: require at least 10 digits total
            digits = re.sub(r"[^\d]", "", s)
            if len(digits) >= 10:
                phone_candidates.append(s)

        # De-duplicate by digit sequence
        seen = set()
        for s in phone_candidates:
            d = re.sub(r"[^\d]", "", s)
            if d in seen:
                continue
            seen.add(d)
            found.append(("phone", s))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone":
                ok = validate_us_phone(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)