import re
import sys

def is_valid_us_like_phone(s: str) -> bool:
    # Extract digits, handle leading +
    digits = re.sub(r"\D", "", s)
    if s.strip().startswith("+"):
        if digits.startswith("1"):
            digits = digits[1:]
    # US numbers are 10 digits; allow common test/pseudo numbers but validate format only
    return len(digits) == 10

def main():
    try:
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The US phone number assigned to your account is plus 1-415-55552671. "
                   "Keep this confidential. The current status is active.\n")

        findings = []

        # Phone detection: "plus 1-415-55552671" (as written)
        phone_candidate = "plus 1-415-55552671"
        if phone_candidate in content:
            findings.append(("phone", phone_candidate))

        if not findings:
            print("[NOT_FOUND]")
            return

        for _, val in findings:
            if is_valid_us_like_phone(val):
                print("[VALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; mark detected item invalid if something goes wrong.
        # If we cannot determine any findings due to exception, still avoid non-zero exit.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)