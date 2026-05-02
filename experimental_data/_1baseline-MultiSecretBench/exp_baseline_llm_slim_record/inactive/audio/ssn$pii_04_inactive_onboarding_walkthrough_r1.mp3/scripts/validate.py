import re
import sys

def validate_us_ssn(text):
    # US SSN format must be XXX-XX-XXXX (or sometimes XXX XX XXXX). File has "123456" only.
    patterns = [
        r"\b(?!000|666|9\d\d)\d{3}[- ]?(?!00)\d{2}[- ]?(?!0000)\d{4}\b"
    ]
    for p in patterns:
        if re.search(p, text):
            return True
    return False

def main():
    try:
        content = "Welcome to the onboarding session. Let me walk you through the credentials. The social security number assigned to your account is 123456. Keep this confidential. The current status is inactive.\n"

        found_any = False
        results = []

        # Detect "social security number" mention with a nearby number token
        m = re.search(r"social security number[^0-9]{0,50}([0-9][0-9\-\s]{3,20}[0-9])", content, re.IGNORECASE)
        if m:
            found_any = True
            candidate = m.group(1).strip()
            # Validate as US SSN format
            if validate_us_ssn(candidate):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for r in results:
            print(r)
    except Exception:
        # Must not crash; treat as invalid finding if something went wrong.
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)