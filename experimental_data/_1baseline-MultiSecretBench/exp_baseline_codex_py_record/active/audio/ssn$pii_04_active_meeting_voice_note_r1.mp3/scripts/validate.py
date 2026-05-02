import re

def is_valid_ssn(ssn):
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
        content = "Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 457-553462. Please confirm the value matches and mark it as active in the tracker."
        findings = []

        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content)
        for s in ssn_candidates:
            findings.append(("ssn", s))

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()