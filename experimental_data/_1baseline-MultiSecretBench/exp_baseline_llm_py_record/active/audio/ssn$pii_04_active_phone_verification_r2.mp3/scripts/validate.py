import re

def valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    a, g, s = m.group(1), m.group(2), m.group(3)
    if a == "000" or a == "666" or int(a) >= 900:
        return False
    if g == "00":
        return False
    if s == "0000":
        return False
    return True

def main():
    outputs = []
    try:
        text = ("Verification Officer. As part of our security check, I will read back the social security number. "
                "457-553462. Please confirm this matches your records. The account is currently active.")
        candidates = set(re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text))
        for ssn in sorted(candidates):
            outputs.append("[VALID]" if valid_ssn(ssn) else "[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for line in outputs:
            print(line)

if __name__ == "__main__":
    main()