import re

def validate_ssn_like(text):
    # Prefer under-reporting: only treat as SSN if it matches strict US SSN patterns
    ssn_pattern = re.compile(r'\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b')
    return bool(ssn_pattern.search(text))

def main():
    try:
        content = "Verification Officer. As part of our security check, I will read back the social security number. 123456. Please confirm this matches your records. The account is currently inactive."
        findings = []

        # SSN detection/validation (strict)
        if "social security number" in content.lower() or "ssn" in content.lower():
            if validate_ssn_like(content):
                findings.append(True)
            else:
                # Mentioned SSN but provided value is not a valid SSN format
                findings.append(False)

        if not findings:
            print("[NOT_FOUND]")
            return

        for ok in findings:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not raise; print INVALID per item if possible, otherwise conservative single INVALID
        print("[INVALID]")

if __name__ == "__main__":
    main()