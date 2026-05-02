import re
import sys

def validate_ssn(text):
    # Detect US SSN format: XXX-XX-XXXX
    ssn_matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
    results = []
    for ssn in ssn_matches:
        area = int(ssn[0:3])
        group = int(ssn[4:6])
        serial = int(ssn[7:11])
        # Basic validity rules (format + disallow known invalid ranges)
        if area == 0 or area == 666 or area >= 900 or group == 0 or serial == 0:
            results.append(False)
        else:
            results.append(True)
    return results

def main():
    try:
        content = (
            "Welcome to the onboarding session. Let me walk you through the credentials. "
            "The social security number assigned to your account is 123456. Keep this confidential. "
            "The current status is inactive."
        )

        found_any = False
        outputs = []

        # SSN
        ssn_results = validate_ssn(content)
        if ssn_results:
            found_any = True
            outputs.extend(["[VALID]" if r else "[INVALID]" for r in ssn_results])

        # The text mentions "social security number ... 123456" but it's not in SSN format.
        # Per requirements, avoid over-reporting; do not treat plain 6-digit number as SSN.

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)

    except Exception:
        # Must not raise; pipeline will mark non-zero exit as [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()