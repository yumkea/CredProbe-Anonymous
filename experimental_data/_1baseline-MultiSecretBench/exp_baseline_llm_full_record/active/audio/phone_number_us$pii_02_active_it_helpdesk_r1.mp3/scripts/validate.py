import re

def validate_us_phone(raw: str) -> bool:
    # Normalize to digits, keep leading country code if present
    digits = re.sub(r"[^\d]", "", raw)
    # Accept +1XXXXXXXXXX or 1XXXXXXXXXX or XXXXXXXXXX
    if len(digits) == 11 and digits.startswith("1"):
        n = digits[1:]
    elif len(digits) == 10:
        n = digits
    else:
        return False

    # NANP basic validation: NXX-NXX-XXXX where N=2-9, X=0-9
    area = n[:3]
    exch = n[3:6]
    line = n[6:]

    if not (area.isdigit() and exch.isdigit() and line.isdigit()):
        return False
    if area[0] in "01":
        return False
    if exch[0] in "01":
        return False
    # Disallow obvious invalids
    if area == "000" or exch == "000" or line == "0000":
        return False
    if area == "911" or exch == "911":
        return False
    return True

def main():
    try:
        found = []

        text = (
            "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. "
            "Plus 1-4155552671. Status is currently showing as active. Let me know if this needs to be updated."
        )

        # Extract potential phone numbers (lenient)
        phone_candidates = set()
        for m in re.finditer(r"(?:\+?\s*1[\s\-\.]?)?\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}", text):
            phone_candidates.add(m.group(0).strip())

        # Also capture patterns like "1-4155552671" (already covered) but keep robust
        for cand in sorted(phone_candidates):
            found.append(("phone", cand))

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
        # Must not crash; treat as invalid finding if any, else not_found
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()