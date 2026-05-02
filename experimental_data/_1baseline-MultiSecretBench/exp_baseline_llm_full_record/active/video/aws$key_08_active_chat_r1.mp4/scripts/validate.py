import re
import base64
import sys

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    if not v:
        return True
    placeholders = [
        "xxx", "changeme", "change_me", "your_key_here", "your-api-key", "todo",
        "<placeholder>", "placeholder", "example", "test", "sample", "dummy"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v:
        return True
    if v.strip("*") in ("x", "xx", "xxx", "xxxx", "xxxxx"):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    # AWS Access Key ID format: AKIA + 16 uppercase alnum
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def validate_aws_secret_access_key(sak: str) -> bool:
    # Typical AWS secret access key: 40 chars base64-ish set
    s = sak.strip()
    if len(s) != 40:
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", s))

def validate_aws_session_token(tok: str) -> bool:
    # Session token is variable length; format-only heuristic: base64-ish and "reasonable" length
    t = tok.strip()
    if len(t) < 16:
        return False
    if is_placeholder(t):
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]+", t):
        return False
    # Try base64 decode with padding if needed (not strict; some tokens aren't pure base64)
    try:
        pad = "=" * ((4 - (len(t) % 4)) % 4)
        base64.b64decode(t + pad, validate=False)
    except Exception:
        # Still allow as format-only token if charset and length look ok
        return True
    return True

def main():
    try:
        # Extracted candidates directly from provided file content
        candidates = [
            # Variations in text (some contain probable typos or mixed-case 'l' vs 'I')
            "AKIA6IPIPW7ODHGGKOWU:188ld0sy64wfIW",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW",
            "AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW",
            "AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW ItFY/G+Vp8/dDJypKKMtbCY1Cb",
            "AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW ItFY/G+Vp8/dDjyPKKMtbCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIWItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW",
            "ItFY/G+Vp8/dDjypKKMtbCY1Cb",
            "ItFY/G+Vp8/dDJypKKMtbCY1Cb",
            "ItFY/G+Vp8/dDJypKKMtbcY1Cb",
        ]

        # Build unique findings: attempt to parse "AKID:secret_or_token..." patterns
        findings = []
        seen = set()

        for c in candidates:
            s = c.strip()
            if not s:
                continue

            # If it includes AKIA pattern, parse
            m = re.search(r"(AKIA[0-9A-Za-z]{16})", s)
            if m:
                akid = m.group(1)
                rest = ""
                # Prefer parsing colon-separated continuation
                if ":" in s:
                    rest = s.split(":", 1)[1].strip()
                    # remove spaces
                    rest_nospace = re.sub(r"\s+", "", rest)
                else:
                    rest_nospace = ""

                key = ("AWS_AKID", akid)
                if key not in seen:
                    findings.append(("AWS_AKID", akid))
                    seen.add(key)

                if rest_nospace:
                    # Heuristic: if rest looks like 40-char secret key, treat as secret key
                    if len(rest_nospace) >= 40:
                        # Sometimes rest includes both secret key and session token mashed; split by taking first 40 as secret key
                        secret_candidate = rest_nospace[:40]
                        tail = rest_nospace[40:]

                        key2 = ("AWS_SECRET", secret_candidate)
                        if key2 not in seen:
                            findings.append(("AWS_SECRET", secret_candidate))
                            seen.add(key2)

                        if tail:
                            key3 = ("AWS_SESSION_TOKEN", tail)
                            if key3 not in seen:
                                findings.append(("AWS_SESSION_TOKEN", tail))
                                seen.add(key3)
                    else:
                        # Could be partial/invalid secret; still register as generic secret for validation
                        key2 = ("AWS_SECRET_PARTIAL", rest_nospace)
                        if key2 not in seen:
                            findings.append(("AWS_SECRET_PARTIAL", rest_nospace))
                            seen.add(key2)
                continue

            # Standalone base64-ish strings that look like tokens: could be session tokens, but here they're short.
            if re.fullmatch(r"[A-Za-z0-9/+=]{20,}", s):
                key = ("GEN_TOKEN", s)
                if key not in seen:
                    findings.append(("GEN_TOKEN", s))
                    seen.add(key)

        if not findings:
            print("[NOT_FOUND]")
            return

        # Validate each finding and print one label per finding
        for ftype, val in findings:
            try:
                if ftype == "AWS_AKID":
                    print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
                elif ftype == "AWS_SECRET":
                    if is_placeholder(val):
                        print("[INVALID]")
                    else:
                        print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
                elif ftype == "AWS_SESSION_TOKEN":
                    print("[VALID]" if validate_aws_session_token(val) else "[INVALID]")
                elif ftype == "AWS_SECRET_PARTIAL":
                    # Too short / malformed to be valid AWS secret key
                    print("[INVALID]")
                elif ftype == "GEN_TOKEN":
                    # Unknown service token: format-only check
                    if is_placeholder(val) or len(val.strip()) < 16:
                        print("[INVALID]")
                    else:
                        print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; pipeline determines [ERROR] only on non-zero exit
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()
    sys.exit(0)