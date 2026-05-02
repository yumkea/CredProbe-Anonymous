import re
import sys

def is_valid_us_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    npa = digits[:3]
    nxx = digits[3:6]
    line = digits[6:]
    if npa[0] in "01" or nxx[0] in "01":
        return False
    if npa == "000" or nxx == "000" or line == "0000":
        return False
    return True

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the US phone number for the integration test. Plus 1-4155552671. This credential is currently flagged active in our system."
        found = []

        # US/international phone detection (lenient, but with US NANP validity check when applicable)
        phone_candidates = set(re.findall(r"(?<!\w)\+?\d[\d\-\s\(\)]{7,}\d(?!\w)", text))
        for cand in phone_candidates:
            digits = re.sub(r"\D", "", cand)
            if cand.strip().startswith("+1") or digits.startswith("1") or len(digits) == 10:
                # Treat as US phone and validate NANP constraints
                found.append(("phone_us", cand, is_valid_us_phone(cand)))
            else:
                # International: basic sanity check (E.164-ish length)
                found.append(("phone_intl", cand, 8 <= len(digits) <= 15))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, _, ok in found:
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()