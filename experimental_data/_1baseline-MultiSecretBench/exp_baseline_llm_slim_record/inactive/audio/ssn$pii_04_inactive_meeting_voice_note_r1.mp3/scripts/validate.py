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

def detect_ssn_candidates(text: str):
    return sorted(set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)))

def main():
    text = ("Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 000-123456. "
            "Please confirm the value matches and mark it as inactive in the tracker.\n")

    found_any = False
    candidates = detect_ssn_candidates(text)

    if not candidates:
        print("[NOT_FOUND]")
        return

    for ssn in candidates:
        found_any = True
        try:
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
        except Exception:
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    main()