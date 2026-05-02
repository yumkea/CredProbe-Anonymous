import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.groups()
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        text = "Verification Officer. As part of our security check, I will read back the social security number. 457-553462. Please confirm this matches your records. The account is currently active."
        findings = []

        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        for c in ssn_candidates:
            findings.append(("[VALID]" if is_valid_ssn(c) else "[INVALID]"))

        if not findings:
            print("[NOT_FOUND]")
        else:
            for f in findings:
                print(f)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()