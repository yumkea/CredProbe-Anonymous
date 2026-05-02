import re
import sys

def cn_id_checksum(id17: str) -> str:
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = sum(int(a) * b for a, b in zip(id17, weights))
    return mapping[s % 11]

def validate_cn_id(idno: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", idno or ""):
        return False
    if idno[:2] in {"00"}:
        return False
    yyyy = int(idno[6:10])
    mm = int(idno[10:12])
    dd = int(idno[12:14])
    if not (1900 <= yyyy <= 2099):
        return False
    if not (1 <= mm <= 12):
        return False
    if not (1 <= dd <= 31):
        return False
    chk = cn_id_checksum(idno[:17])
    return idno[-1].upper() == chk

def extract_targets(text: str):
    # Prefer under-reporting: only take explicit 18-digit CN IDs.
    candidates = set(re.findall(r"\b\d{17}[\dXx]\b", text))
    return sorted(candidates)

def main():
    try:
        file_text = "Yesterday I validated the ID card number for staging. The value is 110105194912310021. Which the system has flagged as inactive. Rotation is scheduled for end of sprint.\n"
        targets = extract_targets(file_text)
        if not targets:
            print("[NOT_FOUND]")
            return
        for t in targets:
            try:
                if validate_cn_id(t):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()