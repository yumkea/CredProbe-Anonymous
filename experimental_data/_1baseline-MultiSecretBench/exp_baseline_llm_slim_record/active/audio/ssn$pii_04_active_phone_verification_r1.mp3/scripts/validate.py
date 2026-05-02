import re
import sys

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
        file_text = (
            "Support agent, could you please confirm your social security number for account verification? "
            "The value we have on record is 457-55-3462. Is that correct?"
        )

        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", file_text))
        if not ssns:
            print("[NOT_FOUND]")
            return

        for ssn in sorted(ssns):
            print("[VALID]" if is_valid_ssn(ssn) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)