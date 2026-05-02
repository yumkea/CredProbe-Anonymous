import re
import json
import base64

def validate_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Basic SSA validity rules (format-only; no external verification)
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    findings = []

    content = (
        "Welcome to the onboarding session. Let me walk you through the credentials. "
        "The social security number assigned to your account is 457-55-3462. "
        "Keep this confidential. The current status is active."
    )

    ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content))
    for ssn in ssns:
        findings.append(("ssn", ssn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "ssn":
                print("[VALID]" if validate_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()