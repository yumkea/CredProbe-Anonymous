import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, b, c = ssn.split("-")
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00" or c == "0000":
        return False
    return True

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 123456. This credential is currently flagged inactive in our system."
        findings = []

        # Strict SSN format detection only
        ssn_matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        for s in ssn_matches:
            findings.append(("[VALID]" if is_valid_ssn(s) else "[INVALID]"))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for label in findings:
                print(label)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()