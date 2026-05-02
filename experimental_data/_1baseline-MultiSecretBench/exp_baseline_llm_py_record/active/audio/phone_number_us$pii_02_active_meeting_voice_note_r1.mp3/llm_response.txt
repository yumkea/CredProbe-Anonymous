import re
import sys

def is_valid_us_like_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[0:3]
    exch = digits[3:6]
    # NANP constraints: area/exchange cannot start with 0 or 1
    if area[0] in "01" or exch[0] in "01":
        return False
    # reject obvious placeholder 555-01xx and other clearly fake patterns
    if area == "555":
        return False
    if exch == "555":
        return False
    if area == "000" or exch == "000" or digits[6:] == "0000":
        return False
    return True

def main():
    findings = []
    text = "Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 141-555-52671. Please confirm the value matches and mark it as active in the tracker."

    # Extract phone-like candidates (lenient)
    candidates = set()
    for m in re.finditer(r"(?:\+?\d[\d\-\s\(\)]{7,}\d)", text):
        cand = m.group(0).strip()
        if len(re.sub(r"\D", "", cand)) >= 10:
            candidates.add(cand)

    # Also capture the explicit "plus " pattern
    for m in re.finditer(r"\bplus\s+([0-9][0-9\-\s]{8,}[0-9])\b", text, flags=re.IGNORECASE):
        cand = m.group(1).strip()
        if len(re.sub(r"\D", "", cand)) >= 10:
            candidates.add(cand)

    for cand in sorted(candidates):
        try:
            if is_valid_us_like_phone(cand):
                findings.append("[VALID]")
            else:
                findings.append("[INVALID]")
        except Exception:
            findings.append("[INVALID]")

    if not findings:
        print("[NOT_FOUND]")
    else:
        for line in findings:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid if something unexpected happens
        print("[INVALID]")
        sys.exit(0)