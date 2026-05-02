import re
import sys

def is_valid_cn_phone(text: str) -> bool:
    # Accept formats like +86 1XXXXXXXXXX with optional separators
    s = re.sub(r"[^\d+]", "", text)
    if s.startswith("+"):
        s = s[1:]
    if s.startswith("86"):
        s = s[2:]
    # Mainland China mobile numbers: 1[3-9]\d{9}
    return bool(re.fullmatch(r"1[3-9]\d{9}", s))

def main():
    try:
        content = ("Welcome to the onboarding session. Let me walk you through the credentials. "
                   "The China phone number assigned to your account is plus 861-281-2345668. "
                   "Keep this confidential. The current status is inactive.\n")

        findings = []

        # Phone (lenient: detect +86 / 86 / "plus 86" with separators)
        phone_candidates = set()
        for m in re.finditer(r"(?:\+?\s*86|plus\s*86)\s*[-\s]?\d[\d\-\s]{8,20}\d", content, flags=re.IGNORECASE):
            phone_candidates.add(m.group(0))

        # Also catch explicit +86XXXXXXXXXXX
        for m in re.finditer(r"\+86[\d\-\s]{10,20}\d", content):
            phone_candidates.add(m.group(0))

        for cand in sorted(phone_candidates):
            findings.append(("phone", cand))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            if kind == "phone":
                print("[VALID]" if is_valid_cn_phone(value) else "[INVALID]")
            else:
                print("[INVALID]")

    except Exception:
        # Must not crash; print INVALID for any processing error
        print("[INVALID]")

if __name__ == "__main__":
    main()