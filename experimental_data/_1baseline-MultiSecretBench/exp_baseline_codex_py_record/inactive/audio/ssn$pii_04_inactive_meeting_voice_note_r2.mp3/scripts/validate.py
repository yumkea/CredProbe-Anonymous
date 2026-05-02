import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    area, group, serial = ssn.split("-")
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00" or serial == "0000":
        return False
    return True

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 123456. This credential is currently flagged inactive in our system."
        findings = []

        # Detect US SSN candidates only in canonical format to avoid false positives
        for m in re.finditer(r"\b\d{3}-\d{2}-\d{4}\b", text):
            findings.append(("ssn", m.group(0)))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()