import re
import sys

def validate_ssn(ssn: str) -> bool:
    # US SSN format must be XXX-XX-XXXX
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.group(1), m.group(2), m.group(3)

    # Basic validity rules (strong enough for format validation as requested)
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        content = (
            "Leaving a quick voice note before the handoff call. The social security number we need to verify "
            "for this sprint is 000-123456. Please confirm the value matches and mark it as inactive in the tracker.\n"
        )

        # Detect SSN candidates (strict)
        ssns = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", content))

        if not ssns:
            print("[NOT_FOUND]")
            return

        for ssn in sorted(ssns):
            print("[VALID]" if validate_ssn(ssn) else "[INVALID]")

    except Exception:
        # Must not crash; treat as invalid validation outcome
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)