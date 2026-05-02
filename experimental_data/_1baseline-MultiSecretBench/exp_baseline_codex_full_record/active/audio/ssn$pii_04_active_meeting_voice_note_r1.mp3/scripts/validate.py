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
        findings = ["457-553462"]
        if not findings:
            print("[NOT_FOUND]")
            return
        for ssn in findings:
            if is_valid_ssn(ssn):
                print("[VALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()