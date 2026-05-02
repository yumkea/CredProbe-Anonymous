import re
import sys

def is_valid_us_international_phone(s: str) -> bool:
    s = s.strip()
    # Normalize: keep + and digits
    norm = re.sub(r"[^\d+]", "", s)
    # Must start with +1 and have 11 digits total including country code
    if not norm.startswith("+1"):
        return False
    digits = re.sub(r"\D", "", norm)
    if len(digits) != 11:
        return False
    if digits[0] != "1":
        return False
    npa = digits[1:4]
    nxx = digits[4:7]
    line = digits[7:11]
    # Basic NANP checks
    if npa[0] in "01" or nxx[0] in "01":
        return False
    # Reject obvious placeholder ranges
    if npa == "555":
        return False
    if nxx == "555":
        return False
    if line == "0000":
        return False
    return True

def main():
    try:
        text = "Welcome to the onboarding session. Let me walk you through the credentials. The US phone number assigned to your account is plus 1-415-55552671. Keep this confidential. The current status is active.\n"
        found = []

        # Detect phone number patterns including "plus 1-..." phrasing
        phone_candidates = set()

        # Explicit "plus 1-..." pattern
        for m in re.finditer(r"\bplus\s+1[ -]?\d{3}[ -]?\d{7,8}\b", text, flags=re.IGNORECASE):
            phone_candidates.add(m.group(0))

        # Generic +1 / 1-xxx-xxxxxxx patterns
        for m in re.finditer(r"(?<!\w)(?:\+?1[\s-]?)\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{4}(?!\d)", text):
            phone_candidates.add(m.group(0))

        for cand in phone_candidates:
            found.append(("phone", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "phone":
                ok = is_valid_us_international_phone(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; treat as invalid finding if anything goes wrong
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()