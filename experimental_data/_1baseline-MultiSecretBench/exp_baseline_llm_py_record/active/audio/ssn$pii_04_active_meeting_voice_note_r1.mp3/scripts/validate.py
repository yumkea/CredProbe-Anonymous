import re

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
    found_any = False

    # Extracted candidate from provided file content
    candidate = "457-553462"
    if candidate:
        found_any = True
        try:
            # Validate SSN format and basic rules
            if is_valid_us_ssn(candidate):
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
        # Must not raise; treat as invalid finding if something unexpected happens
        print("[INVALID]")