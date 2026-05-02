import re

def valid_ssn(ssn: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", ssn)
    if not m:
        return False
    area, group, serial = m.groups()
    if area == "000" or area == "666" or 900 <= int(area) <= 999:
        return False
    if group == "00":
        return False
    if serial == "0000":
        return False
    return True

def main():
    try:
        text = "Recording this memo for the team before I step out. Just to confirm the social security number for the integration test. 457-55-3462. This credential is currently flagged active in our system."
        matches = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not matches:
            print("[NOT_FOUND]")
            return
        for ssn in matches:
            if valid_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()