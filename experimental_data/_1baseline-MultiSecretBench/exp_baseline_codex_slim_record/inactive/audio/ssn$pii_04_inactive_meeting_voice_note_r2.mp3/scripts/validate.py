import re

def is_ssn(text):
    m = re.findall(r'(?<!\d)(\d{3}-\d{2}-\d{4})(?!\d)', text)
    return m

if __name__ == "__main__":
    try:
        content = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 123456. This credential is currently flagged inactive in our system."
        findings = []

        # Detect strict US SSN format only
        ssns = is_ssn(content)
        for _ in ssns:
            findings.append("[VALID]")

        if findings:
            for f in findings:
                print(f)
        else:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")