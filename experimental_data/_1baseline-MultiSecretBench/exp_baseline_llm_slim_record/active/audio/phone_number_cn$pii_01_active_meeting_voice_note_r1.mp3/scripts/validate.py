import re
import sys

def is_cn_mobile(phone: str) -> bool:
    s = re.sub(r"[^\d+]", "", phone)
    if s.startswith("+"):
        s = s[1:]
    # Accept +86 / 86 / direct
    if s.startswith("86"):
        s = s[2:]
    # Mainland China mobile: 1[3-9]\d{9}
    return bool(re.fullmatch(r"1[3-9]\d{9}", s))

def main():
    try:
        content = ("Leaving a quick voicenote before the handoff call. The China phone number we need to verify for this sprint is plus 861-381-2345678. Please confirm the value matches and mark it as active in the tracker.\n")
        found = []

        # Phone detection (international/China in text)
        for m in re.finditer(r"\b(?:\+?\s*86[\s\-]?)?1[3-9](?:[\s\-]?\d){9}\b", content):
            found.append(("phone", m.group(0)))

        # De-duplicate
        uniq = []
        seen = set()
        for t, v in found:
            key = (t, re.sub(r"\s+", "", v))
            if key not in seen:
                seen.add(key)
                uniq.append((t, v))

        if not uniq:
            print("[NOT_FOUND]")
            return

        for t, v in uniq:
            if t == "phone":
                print("[VALID]" if is_cn_mobile(v) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()