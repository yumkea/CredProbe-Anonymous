import re

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, b, c = m.groups()
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00":
        return False
    if c == "0000":
        return False
    return True

def main():
    try:
        text = "Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 000-123456. Please confirm the value matches and mark it as inactive in the tracker."
        found = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not found:
            print("[NOT_FOUND]")
            return
        for ssn in found:
            print("[VALID]" if is_valid_us_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()