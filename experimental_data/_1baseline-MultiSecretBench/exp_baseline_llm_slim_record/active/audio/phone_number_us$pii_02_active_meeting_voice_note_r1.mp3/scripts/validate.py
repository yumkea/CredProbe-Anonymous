import re
import sys

def normalize_phone(s: str) -> str:
    return re.sub(r"[^\d+]", "", s)

def is_valid_e164(s: str) -> bool:
    # Basic E.164: + followed by 8-15 digits, first digit after + is 1-9
    if not s.startswith("+"):
        return False
    digits = s[1:]
    if not digits.isdigit():
        return False
    if len(digits) < 8 or len(digits) > 15:
        return False
    if digits[0] == "0":
        return False
    return True

def main():
    try:
        content = ("Leaving a quick voice note before the handoff call. The US phone number we need to verify for this sprint is plus 141-555-52671. Please confirm the value matches and mark it as active in the tracker.\n")
        found_any = False

        # Detect phone numbers with optional "plus" prefix
        phone_candidates = []
        for m in re.finditer(r"(?i)\bplus\s*([+]?[\d][\d\-\s\(\)]{6,}\d)\b", content):
            phone_candidates.append(m.group(1))
        for m in re.finditer(r"\+\d[\d\-\s\(\)]{6,}\d", content):
            phone_candidates.append(m.group(0))

        # De-duplicate by normalized form
        seen = set()
        for cand in phone_candidates:
            norm = normalize_phone(cand)
            if not norm.startswith("+") and norm.isdigit():
                norm = "+" + norm
            if norm in seen:
                continue
            seen.add(norm)

            # Live validation for PII phone: format check (E.164-ish)
            found_any = True
            if is_valid_e164(norm):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")

    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)