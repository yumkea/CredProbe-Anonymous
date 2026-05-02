import re
import sys

def cn_id_checksum_ok(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dX]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = sum(int(id18[i]) * weights[i] for i in range(17))
    return mapping[total % 11] == id18[-1]

def main():
    try:
        text = "Yesterday I validated the ID card number for staging. The value is 11010519491231002X. Which the system has flagged as active. Rotation is scheduled for end of sprint.\n"

        found = []

        for m in re.finditer(r"\b\d{17}[\dX]\b", text):
            cand = m.group(0)
            # Basic birthdate plausibility check (YYYYMMDD in positions 7-14, 1-indexed)
            yyyy = int(cand[6:10])
            mm = int(cand[10:12])
            dd = int(cand[12:14])
            if 1900 <= yyyy <= 2099 and 1 <= mm <= 12 and 1 <= dd <= 31:
                found.append(("cn_id", cand))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            if kind == "cn_id":
                print("[VALID]" if cn_id_checksum_ok(val) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)