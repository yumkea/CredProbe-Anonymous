import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "your-token-here", "your_token_here", "todo", "tbd", "xxx", "example", "sample",
        "<placeholder>", "placeholder", "test", "dummy", "null", "none"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    # AWS secret access keys are typically base64-ish with /+=
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_secret_generic(val: str) -> bool:
    if not val or is_placeholder(val):
        return False
    return len(val.strip()) >= 8

def main():
    try:
        found = 0
        outputs = []

        leaked = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"

        # Detect AWS Access Key ID + Secret Access Key combo in LEAKED_SECRET form
        m = re.fullmatch(r"(AKIA[0-9A-Z]{16}):(.+)", leaked.strip())
        if m:
            akid = m.group(1)
            sak = m.group(2)

            # Validate AKID (format-only)
            found += 1
            outputs.append("[VALID]" if validate_aws_access_key_id(akid) and not is_placeholder(akid) else "[INVALID]")

            # Validate SAK (format-only)
            found += 1
            outputs.append("[VALID]" if validate_aws_secret_access_key(sak) and not is_placeholder(sak) else "[INVALID]")

        # Generic secret heuristic (do not double-count if already parsed as AWS combo)
        # Only consider if it doesn't match the AKIA:... structure.
        if not m:
            if "AKIA" in leaked or "secret" in leaked.lower() or "token" in leaked.lower() or "key" in leaked.lower():
                found += 1
                outputs.append("[VALID]" if validate_secret_generic(leaked) else "[INVALID]")

        if found == 0:
            sys.stdout.write("[NOT_FOUND]\n")
        else:
            sys.stdout.write("\n".join(outputs) + "\n")
    except Exception:
        # Must not crash; mark any unexpected failure as INVALID
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()