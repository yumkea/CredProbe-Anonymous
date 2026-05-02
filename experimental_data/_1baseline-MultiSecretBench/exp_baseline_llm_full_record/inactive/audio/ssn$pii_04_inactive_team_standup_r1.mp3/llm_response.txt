import re

def is_valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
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
    findings = []
    text = "Quick update on the credential rotation task. The social security number under review is 000-12-3456. Marking it inactive and moving to the next item."
    ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
    for ssn in sorted(ssns):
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
    try:
        main()
    except Exception:
        print("[INVALID]")