import re

def validate_ssn(text: str) -> bool:
    m = re.search(r"\b(\d{3})-(\d{2})-(\d{4})\b", text)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    if area == "000" or area == "666" or area.startswith("9"):
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    content = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 000-123456. Is that correct?"
    found_any = False

    # SSN detection (strict)
    if re.search(r"\b\d{3}-\d{2}-\d{4}\b", content):
        found_any = True
        try:
            print("[VALID]" if validate_ssn(content) else "[INVALID]")
        except Exception:
            print("[INVALID]")
    else:
        # Detect near-miss SSN-like pattern to avoid false positives: 000-123456 (missing hyphen)
        if re.search(r"\b\d{3}-\d{6}\b", content):
            found_any = True
            print("[INVALID]")

    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")