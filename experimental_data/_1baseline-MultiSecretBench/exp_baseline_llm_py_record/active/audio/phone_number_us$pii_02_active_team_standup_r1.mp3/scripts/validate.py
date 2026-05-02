import re
import sys

def validate_us_like_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    exch = digits[3:6]
    line = digits[6:]
    if area[0] in "01" or exch[0] in "01":
        return False
    if area == "000" or exch == "000" or line == "0000":
        return False
    return True

def main():
    try:
        text = "Quick update on the credential rotation task. The US phone number under review is plus 141-555-52671. Marking it active and moving to the next item."
        found_any = False
        labels = []

        # Detect phone numbers (prefer explicit "plus" mention)
        candidates = []
        for m in re.finditer(r"\bplus\s+([+\d][\d\-\s().]{7,}\d)\b", text, flags=re.IGNORECASE):
            candidates.append(m.group(1))
        for m in re.finditer(r"\+?\d[\d\-\s().]{8,}\d", text):
            candidates.append(m.group(0))

        # De-duplicate while preserving order
        seen = set()
        uniq = []
        for c in candidates:
            c_norm = re.sub(r"\s+", " ", c.strip())
            if c_norm not in seen:
                seen.add(c_norm)
                uniq.append(c_norm)

        for c in uniq:
            digits = re.sub(r"\D", "", c)
            # Under-report unless it looks like a US(+1) number and/or explicitly has country code
            if digits.startswith("1") and len(digits) in (11,):
                found_any = True
                labels.append("[VALID]" if validate_us_like_phone(c) else "[INVALID]")
            elif c.strip().startswith("+1") and len(digits) == 11:
                found_any = True
                labels.append("[VALID]" if validate_us_like_phone(c) else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for lab in labels:
                print(lab)

    except Exception:
        # Must not crash; print invalid for the detected item or as a fallback single line.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)