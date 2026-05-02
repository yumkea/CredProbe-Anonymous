import re
import sys

def cn_id_checksum_ok(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mapping = "10X98765432"
    total = 0
    for i, ch in enumerate(id18[:17]):
        total += int(ch) * weights[i]
    check = mapping[total % 11]
    return check == id18[-1].upper()

def main():
    found_any = False

    # Extracted from provided file content (hardcoded as literal)
    cn_id = "110105194912310021"

    # Validate China mainland 18-digit ID number + check digit
    found_any = True
    try:
        if cn_id_checksum_ok(cn_id):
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
        # Must not raise; mark as invalid if unexpected error occurs
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)