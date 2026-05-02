import re
import sys

def is_valid_us_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1") and len(digits) == 11:
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[0:3]
    nxx = digits[3:6]
    line = digits[6:10]
    if npa[0] in ("0", "1"):
        return False
    if nxx[0] in ("0", "1"):
        return False
    if npa == "000" or nxx == "000" or line == "0000":
        return False
    return True

def main():
    findings = []
    text = (
        "IT Help Desk. This is Alex. I am reading back the US phone number from the ticketing system. "
        "Plus 1-111-555-2671. Status is currently showing as inactive. Let me know if this needs to be updated."
    )

    phone_candidates = set()
    for m in re.finditer(r"(?i)\b(?:\+?1[\s\-\.]?)?(?:\(?\d{3}\)?[\s\-\.]?)\d{3}[\s\-\.]?\d{4}\b", text):
        phone_candidates.add(m.group(0))

    for ph in sorted(phone_candidates):
        findings.append(("phone", ph))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        if kind == "phone":
            ok = is_valid_us_phone(val)
            print("[VALID]" if ok else "[INVALID]")
        else:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)