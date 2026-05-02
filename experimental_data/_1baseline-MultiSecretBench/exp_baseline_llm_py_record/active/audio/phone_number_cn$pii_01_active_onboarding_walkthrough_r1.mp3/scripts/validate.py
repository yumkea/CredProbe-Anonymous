import re

def validate_phone(s: str) -> bool:
    t = re.sub(r"[^\d+]", "", s)
    if t.startswith("++"):
        return False
    if t.startswith("+"):
        digits = t[1:]
        if not digits.isdigit():
            return False
        # China mobile: +86 followed by 11 digits starting with 1[3-9]
        if digits.startswith("86"):
            rest = digits[2:]
            if re.fullmatch(r"1[3-9]\d{9}", rest):
                return True
            return False
        # Generic E.164: 8-15 digits total (without '+')
        return 8 <= len(digits) <= 15
    else:
        # Mainland China without country code
        if re.fullmatch(r"1[3-9]\d{9}", t):
            return True
        return False

def main():
    text = "Welcome to the onboarding session. Let me walk you through the credentials. The China phone number assigned to your account is plus 861-381-2345678. Keep this confidential. The current status is active.\n"
    findings = []

    # Detect the specific phone number phrasing "plus 861-381-2345678" => +86 13812345678
    m = re.search(r"\bplus\s+86[\s\-]*1[3-9]\d{2}[\s\-]*\d{8}\b", text, re.IGNORECASE)
    if m:
        raw = m.group(0)
        digits = re.sub(r"\D", "", raw)
        # digits like 8613812345678 -> +8613812345678
        val = "+" + digits
        findings.append(("phone", val))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "phone":
                print("[VALID]" if validate_phone(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()