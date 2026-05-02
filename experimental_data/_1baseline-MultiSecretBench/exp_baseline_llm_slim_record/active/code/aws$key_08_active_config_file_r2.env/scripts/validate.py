import re
import base64

def is_placeholder(s: str) -> bool:
    v = s.strip().strip('"').strip("'")
    vlow = v.lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "todo",
        "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test",
        "dummy", "sample", "replace_me", "replace-me"
    ]
    if vlow in placeholders:
        return True
    if all(ch in "x*-" for ch in vlow) and len(vlow) >= 3:
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or "") is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret access keys are typically 40 chars in base64-ish charset
    if sak is None:
        return False
    if len(sak) != 40:
        return False
    if re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is None:
        return False
    # Light sanity: decodable-ish base64 when padded (may fail for some valid keys; keep lenient)
    try:
        padded = sak + "=" * ((4 - (len(sak) % 4)) % 4)
        base64.b64decode(padded.encode("ascii"), validate=False)
    except Exception:
        pass
    return True

def main():
    try:
        content = (
            'APP_NAME=shadowforge\n'
            'SECRET_TYPE="AWS Access Key ID"\n'
            'SECRET_STATUS="active"\n'
            'LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb"\n'
            'FEATURE_CAPTURE=true\n'
            'REQUEST_TIMEOUT=30\n'
        )

        found_any = False
        outputs = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                akid, sak = leaked.split(":", 1)
                akid = akid.strip()
                sak = sak.strip()
                if akid and sak:
                    found_any = True
                    if is_placeholder(akid) or is_placeholder(sak):
                        outputs.append("[INVALID]")
                    else:
                        ok = validate_aws_access_key_id(akid) and validate_aws_secret_access_key(sak)
                        outputs.append("[VALID]" if ok else "[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
            return

        for line in outputs:
            print(line)
    except Exception:
        # Must not crash; treat as invalid finding if anything was being processed, else not found
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()