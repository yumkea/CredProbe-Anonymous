import re

def is_valid_ssn(ssn: str) -> bool:
    if not re.fullmatch(r"\d{3}-\d{2}-\d{4}", ssn):
        return False
    a, b, c = ssn.split("-")
    if a == "000" or a == "666" or 900 <= int(a) <= 999:
        return False
    if b == "00":
        return False
    if c == "0000":
        return False
    return True

def main():
    try:
        text = "Hi, you have reached the IT support line. For ticket resolution, the social security number has been set to 000-123456. Current classification in the portal is inactive. Please rotate after confirming."
        candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        if not candidates:
            print("[NOT_FOUND]")
            return
        for c in candidates:
            if is_valid_ssn(c):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()