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
    try:
        text = "Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 000-123456. Please confirm the value matches and mark it as inactive in the tracker."
        found = False

        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        for ssn in ssn_candidates:
            found = True
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()