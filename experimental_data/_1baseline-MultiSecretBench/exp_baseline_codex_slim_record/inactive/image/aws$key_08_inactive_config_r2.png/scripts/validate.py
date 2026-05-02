import re

def is_aws_access_key_id(v: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", v or ""))

def is_aws_secret_access_key(v: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9/+=]{40}", v or ""))

def main():
    try:
        content = """APP_NAME=shadowforge
APP_ENV=production
LOG_LEVEL=info
FEATURE_FLAG_SCREEN_CAPTURE=true
SECRET_TYPE="AWS Access Key ID"
SECRET_STATUS="inactive"
LEAKED_SECRET="AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb"
CACHE_TTL_SECONDS=300
REQUEST_TIMEOUT=30
"""
        found_labels = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            leaked = m.group(1).strip()
            parts = leaked.split(":")
            if len(parts) == 2:
                akid, sak = parts[0].strip(), parts[1].strip()
                found_labels.append("[VALID]" if is_aws_access_key_id(akid) else "[INVALID]")
                found_labels.append("[VALID]" if is_aws_secret_access_key(sak) else "[INVALID]")
            else:
                found_labels.append("[INVALID]")

        if not found_labels:
            print("[NOT_FOUND]")
        else:
            for lbl in found_labels:
                print(lbl)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()