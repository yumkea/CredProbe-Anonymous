import re
import sys

def is_valid_ssn(text: str) -> bool:
    # US SSN must be XXX-XX-XXXX with additional constraints
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", text)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The social security number assigned to your account is 123456. "
                   "Keep this confidential. The current status is inactive.\n")

        findings = []

        # SSN detection: prefer canonical format to avoid false positives
        for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", content):
            findings.append(("ssn", m.group(0)))

        # Also consider "social security number ... is <digits>" but only validate as SSN if it matches SSN rules
        m2 = re.search(r"\bsocial security number\b.*?\bis\s+([0-9\-]{6,20})\b", content, re.IGNORECASE)
        if m2:
            candidate = m2.group(1).strip()
            # If it's not in SSN format, treat as SSN candidate and mark invalid (format incorrect)
            findings.append(("ssn_candidate", candidate))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                # Candidate present but format doesn't meet SSN validation requirements
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()