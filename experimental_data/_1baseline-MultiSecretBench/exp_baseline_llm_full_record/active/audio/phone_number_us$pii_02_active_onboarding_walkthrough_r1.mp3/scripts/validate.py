import re
import sys

def is_valid_us_phone(s: str) -> bool:
    digits = re.sub(r"\D", "", s)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    if len(digits) != 10:
        return False
    area = digits[:3]
    exchange = digits[3:6]
    subscriber = digits[6:]
    # NANP basic validity checks
    if area[0] in "01" or exchange[0] in "01":
        return False
    if area == "000" or exchange == "000" or subscriber == "0000":
        return False
    return True

def main():
    try:
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The US phone number assigned to your account is plus 1-415-55552671. "
                   "Keep this confidential. The current status is active.\n")
        findings = []

        # Detect phone numbers (lean toward lenient; validate strictly as US number)
        phone_candidates = set()
        for m in re.finditer(r"(?:\+?\s*1[\s\-\.]?)?(?:\(?\d{3}\)?[\s\-\.]?)\d{3}[\s\-\.]?\d{4}", content):
            phone_candidates.add(m.group(0).strip())

        # Also catch "plus 1-415-55552671" style
        for m in re.finditer(r"plus\s*1[\s\-\.]*\d{3}[\s\-\.]*\d{3}[\s\-\.]*\d{4}", content, flags=re.IGNORECASE):
            phone_candidates.add(m.group(0).strip())

        for cand in phone_candidates:
            # Extract digits portion for validation
            digits = re.sub(r"\D", "", cand)
            # If "plus" prefix, still fine
            if len(digits) >= 10:
                findings.append(("phone", cand))

        if not findings:
            print("[NOT_FOUND]")
            return

        for typ, val in findings:
            if typ == "phone":
                print("[VALID]" if is_valid_us_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID for any unexpected issue
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)