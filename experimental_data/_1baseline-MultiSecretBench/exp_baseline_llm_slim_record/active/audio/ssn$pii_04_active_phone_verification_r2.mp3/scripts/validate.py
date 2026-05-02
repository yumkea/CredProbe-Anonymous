import re

def is_valid_us_ssn(s: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", s)
    if not m:
        return False
    a, g, s4 = m.group(1), m.group(2), m.group(3)
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if g == "00":
        return False
    if s4 == "0000":
        return False
    return True

def main():
    findings = []

    text = ("Verification Officer. As part of our security check, I will read back the social security number. "
            "457-553462. Please confirm this matches your records. The account is currently active.")

    # SSN candidates (strict US format XXX-XX-XXXX)
    ssn_candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
    for ssn in sorted(ssn_candidates):
        findings.append(("ssn", ssn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "ssn":
                print("[VALID]" if is_valid_us_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")