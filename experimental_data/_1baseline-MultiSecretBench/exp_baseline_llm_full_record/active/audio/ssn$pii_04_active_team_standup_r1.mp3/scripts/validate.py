import re

def valid_us_ssn(s: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", s)
    if not m:
        return False
    a, g, se = m.group(1), m.group(2), m.group(3)
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if g == "00":
        return False
    if se == "0000":
        return False
    return True

def main():
    try:
        findings = []
        ssn = "457-55-3462"
        findings.append(("ssn", ssn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "ssn":
                print("[VALID]" if valid_us_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()