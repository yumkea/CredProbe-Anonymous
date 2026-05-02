import re
import base64

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().strip('"').strip("'")
    if not v:
        return True
    low = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key", "yourapikey", "your-token-here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "sample", "test"
    ]
    if low in placeholders:
        return True
    if any(p in low for p in ["<your", "your_", "replace_me", "replace-me"]):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    v = sak.strip()
    if len(v) != 40:
        return False
    # AWS secret access key is typically base64-ish charset
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v))

def main():
    # Extracted from provided file content (hardcoded, no file I/O)
    candidates = [
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbcY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDJypKKMtbyC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbyC1Cb",
        "AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIWItFY/G+Vp8/dDJypKKMtbCY1Cb",
    ]

    findings = []
    seen = set()

    for s in candidates:
        if s in seen:
            continue
        seen.add(s)

        if ":" in s:
            akid, rest = s.split(":", 1)
            akid = akid.strip()
            rest = rest.strip()
            if validate_aws_access_key_id(akid):
                findings.append(("aws_access_key_id", akid))
                # Heuristic: if rest length looks like AWS secret key, treat as such
                # Only use the first 40 chars if the remainder has extra junk.
                if rest and len(rest) >= 40:
                    possible_sak = rest[:40]
                    findings.append(("aws_secret_access_key", possible_sak))
                else:
                    # Not a plausible secret; still record as generic token-like string if non-empty
                    if rest and not is_placeholder(rest) and len(rest) >= 8:
                        findings.append(("generic_secret", rest))
            else:
                # Not AKIA format; treat whole as generic token if reasonable
                if not is_placeholder(s) and len(s.strip()) >= 8:
                    findings.append(("generic_secret", s.strip()))
        else:
            if validate_aws_access_key_id(s.strip()):
                findings.append(("aws_access_key_id", s.strip()))
            elif not is_placeholder(s) and len(s.strip()) >= 8:
                findings.append(("generic_secret", s.strip()))

    if not findings:
        print("[NOT_FOUND]")
        return

    # Validate and print one label per finding
    for kind, value in findings:
        try:
            if kind == "aws_access_key_id":
                print("[VALID]" if validate_aws_access_key_id(value) else "[INVALID]")
            elif kind == "aws_secret_access_key":
                # Format-only validation as required
                ok = validate_aws_secret_access_key(value) and not is_placeholder(value)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_secret":
                ok = (not is_placeholder(value)) and (len(value.strip()) >= 8)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must never crash; do not print [ERROR]
        print("[INVALID]")