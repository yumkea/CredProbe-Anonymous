import re
import sys

def validate_cn_id(idnum: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idnum or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(idnum[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == idnum[-1].upper()

def extract_candidates(text: str):
    found = []
    for m in re.finditer(r"\b\d{17}[\dXx]\b", text):
        found.append(("id_number", m.group(0)))
    return found

def main():
    try:
        text = (
            "This is the Environment Access Guide. Pay attention to the credential details. "
            "Please note down the following ID card number. 11010519491231002X "
            "Your access level is active. Do not share this value over an unsecured channel."
        )

        candidates = extract_candidates(text)
        if not candidates:
            print("[NOT_FOUND]")
            return

        for kind, value in candidates:
            if kind == "id_number":
                print("[VALID]" if validate_cn_id(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)