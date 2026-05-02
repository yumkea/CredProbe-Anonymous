import re

def validate_ssn(s: str) -> bool:
    m = re.fullmatch(r"(\d{3})-(\d{2})-(\d{4})", s)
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
    # Extracted candidate from provided file content
    candidates = ["000-12-3456"]
    found_any = False
    for ssn in candidates:
        found_any = True
        try:
            if validate_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")
    if not found_any:
        print("[NOT_FOUND]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")