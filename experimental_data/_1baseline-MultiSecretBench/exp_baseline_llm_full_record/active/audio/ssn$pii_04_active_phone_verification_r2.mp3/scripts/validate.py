import re

def is_valid_ssn(s: str) -> bool:
    # US SSN strict format: AAA-GG-SSSS
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", s)
    if not m:
        return False
    aaa, gg, ssss = m.group(1), m.group(2), m.group(3)
    if aaa == "000" or gg == "00" or ssss == "0000":
        return False
    if aaa == "666":
        return False
    if 900 <= int(aaa) <= 999:
        return False
    return True

def main():
    found = []

    # Extracted candidate from provided file content
    candidate_ssn = "457-553462"

    # Detect SSN-like pattern; validate strictly
    if re.search(r"\b\d{3}-\d{6}\b", candidate_ssn):
        found.append(("ssn", candidate_ssn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    main()