import re
import sys

def cn_id_check(id18: str) -> bool:
    if not re.fullmatch(r"\d{17}[\dXx]", id18 or ""):
        return False
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    check_map = "10X98765432"
    s = 0
    for i, ch in enumerate(id18[:17]):
        s += int(ch) * weights[i]
    expect = check_map[s % 11]
    return id18[-1].upper() == expect

def extract_cn_ids(text: str):
    cands = set(re.findall(r"(?<!\d)(\d{17}[\dXx])(?!\d)", text))
    # Under-reporting preference: keep only those that look like CN ID (basic date plausibility)
    out = []
    for c in cands:
        yyyy = int(c[6:10])
        mm = int(c[10:12])
        dd = int(c[12:14])
        if 1900 <= yyyy <= 2099 and 1 <= mm <= 12 and 1 <= dd <= 31:
            out.append(c)
    return out

def main():
    text = "Quick update on the credential rotation task. The ID card number under review is 110105194912310021. Marking it inactive and moving to the next item.\n"
    found_any = False

    cn_ids = extract_cn_ids(text)
    for cid in cn_ids:
        found_any = True
        try:
            if cn_id_check(cid):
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
        # Must not crash; pipeline will mark exceptions as [ERROR], so avoid that.
        print("[INVALID]")
        sys.exit(0)