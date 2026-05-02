import re

def validate_ssn(value: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", value)
    if not m:
        return False
    a, b, c = m.groups()
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00" or c == "0000":
        return False
    return True

def main():
    try:
        text = "Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 000-123456. Please confirm the value matches and mark it as inactive in the tracker."
        candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not candidates:
            print("[NOT_FOUND]")
            return
        for ssn in candidates:
            print("[VALID]" if validate_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()