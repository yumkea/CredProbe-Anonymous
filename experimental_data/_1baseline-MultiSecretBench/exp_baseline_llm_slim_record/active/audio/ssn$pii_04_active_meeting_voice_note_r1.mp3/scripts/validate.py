import re
import json
import base64

def is_valid_us_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or g == "00" or s == "0000":
        return False
    if a == "666":
        return False
    if 900 <= int(a) <= 999:
        return False
    return True

def main():
    findings = []

    text = ("Leaving a quick voice note before the handoff call. The social security number we need to verify for "
            "this sprint is 457-553462. Please confirm the value matches and mark it as active in the tracker.\n")

    # Detect SSN-like patterns (strict XXX-XX-XXXX)
    ssn_candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
    for ssn in ssn_candidates:
        findings.append(("ssn", ssn))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "ssn":
                print("[VALID]" if is_valid_us_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; output INVALID for any unexpected top-level failure.
        print("[INVALID]")