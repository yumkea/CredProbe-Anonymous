import re

def detect_candidates(text: str):
    cands = []

    # US SSN strict pattern
    for m in re.finditer(r"\b(?!000|666|9\d\d)(\d{3})-(?!00)(\d{2})-(?!0000)(\d{4})\b", text):
        cands.append(("ssn", m.group(0)))

    # Also consider 9 consecutive digits as possible SSN (lenient), but avoid short numbers
    for m in re.finditer(r"\b\d{9}\b", text):
        cands.append(("ssn9", m.group(0)))

    return cands

def validate_ssn_strict(ssn: str) -> bool:
    m = re.fullmatch(r"(?!000|666|9\d\d)(\d{3})-(?!00)(\d{2})-(?!0000)(\d{4})", ssn)
    return m is not None

def validate_ssn_9digits(ssn9: str) -> bool:
    if not re.fullmatch(r"\d{9}", ssn9):
        return False
    area = int(ssn9[0:3])
    group = int(ssn9[3:5])
    serial = int(ssn9[5:9])
    if area == 0 or area == 666 or (900 <= area <= 999):
        return False
    if group == 0:
        return False
    if serial == 0:
        return False
    return True

def main():
    text = ("Recording this memo for the team before I step out. Just to confirm the social security number "
            "for the integration test. 123456. This credential is currently flagged inactive in our system.\n")
    found = detect_candidates(text)

    if not found:
        print("[NOT_FOUND]")
        return

    printed_any = False
    for typ, val in found:
        try:
            if typ == "ssn":
                ok = validate_ssn_strict(val)
            elif typ == "ssn9":
                ok = validate_ssn_9digits(val)
            else:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
            printed_any = True
        except Exception:
            print("[INVALID]")
            printed_any = True

    if not printed_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")