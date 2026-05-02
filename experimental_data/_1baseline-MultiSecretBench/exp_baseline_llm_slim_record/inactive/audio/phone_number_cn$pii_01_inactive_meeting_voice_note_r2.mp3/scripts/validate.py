import re
import sys

def validate_cn_phone(s: str) -> bool:
    s = s.strip()
    digits = re.sub(r"[^\d]", "", s)
    if digits.startswith("86"):
        digits = digits[2:]
    if digits.startswith("0"):
        digits = digits.lstrip("0")
    # Mainland China mobile: 11 digits starting with 1[3-9]
    if re.fullmatch(r"1[3-9]\d{9}", digits):
        return True
    return False

def main():
    try:
        text = ("Recording this memo for the team before I step out. Just to confirm the China phone number for the integration test. "
                "Plus 86-128-12345668. This credential is currently flagged inactive in our system.\n")
        found = []

        # Phone-like patterns (international with +, spaces, dashes)
        phone_candidates = set()
        for m in re.finditer(r"(\+?\s*\d[\d\-\s]{7,}\d)", text):
            cand = m.group(1).strip()
            if len(re.sub(r"[^\d]", "", cand)) >= 10:
                phone_candidates.add(cand)

        # Also capture explicit "Plus 86-..." style without leading +
        for m in re.finditer(r"\b86[\-\s]?\d{2,4}[\-\s]?\d{6,10}\b", text):
            phone_candidates.add(m.group(0).strip())

        # Validate detected phone numbers
        for cand in sorted(phone_candidates):
            if "86" in re.sub(r"[^\d]", "", cand):
                found.append(("phone_cn", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        for _, value in found:
            ok = validate_cn_phone(value)
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid findings if any, otherwise not found.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)