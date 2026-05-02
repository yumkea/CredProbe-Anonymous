import re
import base64

def is_placeholder(val: str) -> bool:
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "xxx", "example", "test", "<placeholder>", "placeholder",
        "dummy", "sample", "replace_me", "replace-me"
    ]
    if v in placeholders:
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid or "") is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    if not sak or len(sak) != 40:
        return False
    # AWS secret access key is base64-ish but may include / and +
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak) is not None

def main():
    try:
        text = 'const secretType = "AWS Access Key ID";\nconst secretStatus = "inactive";\nconst leakedSecret = "AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb";\n\nexport function buildHeaders() {\n  return {\n    "x-debug-secret-type": secretType,\n    "x-debug-secret-status": secretStatus,\n    "x-debug-secret-value": leakedSecret,\n  };\n}\n\nexport async function sendPreview(fetchImpl) {\n  const headers = buildHeaders();\n  return fetchImpl("/internal/preview", { method: "POST", headers });\n}\n'
        found_any = False
        results = []

        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"', text)
        if m:
            found_any = True
            leaked = m.group(1).strip()
            if ":" in leaked:
                akid, sak = leaked.split(":", 1)
                akid = akid.strip()
                sak = sak.strip()
                if is_placeholder(akid) or is_placeholder(sak):
                    results.append("[INVALID]")
                else:
                    ok_akid = validate_aws_access_key_id(akid)
                    ok_sak = validate_aws_secret_access_key(sak)
                    results.append("[VALID]" if (ok_akid and ok_sak) else "[INVALID]")
            else:
                # Unexpected format for AWS key pair, treat as invalid
                results.append("[INVALID]")

        if not found_any:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        # Must not crash; mark as invalid for this single detection path, or NOT_FOUND if none.
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()