import re
import sys

def validate_ssn_format(ssn: str) -> bool:
    # US SSN must be XXX-XX-XXXX
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)
    # Basic validity rules
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    outputs = []
    text = "Support agent, could you please confirm your social security number for account verification? The value we have on record is 000-123456. Is that correct?\n"

    # Detect SSN-like patterns; validate only strict SSN format
    candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b|\b\d{3}-\d{6}\b", text))
    for cand in sorted(candidates):
        try:
            if validate_ssn_format(cand):
                outputs.append("[VALID]")
            else:
                outputs.append("[INVALID]")
        except Exception:
            outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; treat as invalid if something unexpected happens
        print("[INVALID]")
        sys.exit(0)
    sys.exit(0)