import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn.strip())
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or g == "00" or s == "0000":
        return False
    if a == "666" or 900 <= int(a) <= 999:
        return False
    if a == "078" and g == "05" and s == "1120":
        return False
    return True

def main():
    findings = []
    text = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 457-55-3462. This credential is currently flagged active in our system."
    ssns = sorted(set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)))
    for ssn in ssns:
        findings.append(is_valid_ssn(ssn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ok in findings:
        print("[VALID]" if ok else "[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")