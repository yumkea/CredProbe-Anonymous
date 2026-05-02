import re
import sys

def is_cn_phone(value: str) -> bool:
    v = value.strip()
    v = re.sub(r"[ \t()-]", "", v)
    if v.startswith("+"):
        v2 = v[1:]
    else:
        v2 = v
    if v2.startswith("86"):
        n = v2[2:]
    else:
        n = v2
    return bool(re.fullmatch(r"1[3-9]\d{9}", n))

def main():
    try:
        content = ("Support agent, could you please confirm your China phone number for account verification? "
                   "The value we have on record is plus 8613812345678. Is that correct?\n")
        found = []

        # Detect explicit "+ <digits>" and also "plus <digits>" patterns
        for m in re.finditer(r"(?:\+|plus\s+)(86)?(1[3-9]\d{9})\b", content, flags=re.IGNORECASE):
            full = ("+86" if (m.group(1) or True) else "") + m.group(2)
            found.append(full)

        # Also detect bare international style "86" + mobile
        for m in re.finditer(r"\b86(1[3-9]\d{9})\b", content):
            found.append("+86" + m.group(1))

        # De-duplicate
        uniq = []
        seen = set()
        for v in found:
            if v not in seen:
                seen.add(v)
                uniq.append(v)

        if not uniq:
            print("[NOT_FOUND]")
            return

        for v in uniq:
            try:
                print("[VALID]" if is_cn_phone(v) else "[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; if something unexpected happens, prefer NOT_FOUND only if nothing was processed
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)