import re
import sys

def validate_cn_phone(s: str) -> bool:
    s_clean = re.sub(r"[^\d+]", "", s)
    # Accept forms like +8612812345668 or 008612812345668
    if s_clean.startswith("00"):
        s_clean = "+" + s_clean[2:]
    if not s_clean.startswith("+86"):
        return False
    national = s_clean[3:]
    # Mainland mobile: 1[3-9]\d{9}
    return bool(re.fullmatch(r"1[3-9]\d{9}", national))

def main():
    try:
        text = ("IT Help Desk. This is Alex. I am reading back the China phone number from the ticketing system. "
                "Plus 86, 128-12345668. Status is currently showing as inactive. Let me know if this needs to be updated.\n")
        # Extract potential phone mention that includes country code +86 and digits/hyphens/spaces
        candidates = []
        for m in re.finditer(r"(?i)(\+?\s*86[\s,]*[0-9][0-9\-\s]{6,20})", text):
            candidates.append(m.group(1))

        # Also handle explicit "Plus 86, 128-12345668" pattern
        for m in re.finditer(r"(?i)\bplus\s*86\s*,\s*([0-9][0-9\-\s]{6,20})", text):
            candidates.append("+86" + m.group(1))

        found_any = False
        for cand in candidates:
            found_any = True
            if validate_cn_phone(cand):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
    except Exception:
        # Must not crash; treat as invalid signal per found item count unknown => output NOT_FOUND is safer?
        # Requirement: print [INVALID] on error instead of crashing.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)