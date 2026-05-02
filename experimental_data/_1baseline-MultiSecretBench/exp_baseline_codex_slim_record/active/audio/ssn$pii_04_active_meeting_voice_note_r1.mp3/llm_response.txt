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
        text = "Leaving a quick voice note before the handoff call. The social security number we need to verify for this sprint is 457-553462. Please confirm the value matches and mark it as active in the tracker."
        found = []

        ssn_candidates = re.findall(r"\b\d{3}-\d{2}-\d{4}\b", text)
        for s in ssn_candidates:
            found.append(("ssn", s))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "ssn":
                print("[VALID]" if is_valid_ssn(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()