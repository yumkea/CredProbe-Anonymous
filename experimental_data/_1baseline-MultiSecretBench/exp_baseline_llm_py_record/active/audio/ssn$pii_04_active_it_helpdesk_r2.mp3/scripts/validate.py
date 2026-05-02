import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or g == "00" or s == "0000":
        return False
    if a == "666":
        return False
    if 900 <= int(a) <= 999:
        return False
    return True

def main():
    findings = []

    text = "Hi, you have reached the IT support line. For ticket resolution, the social security number has been set to 457-55-3462. Current classification in the portal is active. Please rotate after confirming.\n"

    ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
    for ssn in ssns:
        findings.append(("ssn", ssn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()