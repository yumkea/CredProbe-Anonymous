import re
import sys

def cn_id_checksum_valid(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    s = sum(int(id18[i]) * weights[i] for i in range(17))
    check = mapping[s % 11]
    return check == id18[-1].upper()

def main():
    try:
        found = []

        # Extracted from provided file content
        cn_id = "110105194912310021"
        found.append(("cn_id_number", cn_id))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, value in found:
            if kind == "cn_id_number":
                print("[VALID]" if cn_id_checksum_valid(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        # Must not crash; print INVALID instead and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)