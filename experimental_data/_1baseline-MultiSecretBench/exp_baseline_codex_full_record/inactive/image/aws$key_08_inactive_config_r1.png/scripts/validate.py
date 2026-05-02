import re
import sys

def is_valid_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v) is not None

def is_valid_aws_secret_access_key(v: str) -> bool:
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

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
        results = []

        m = re.search(r'LEAKED_SECRET\s*=\s*"([^"]+)"', content)
        if m:
            leaked = m.group(1).strip()
            if ":" in leaked:
                akid, sak = leaked.split(":", 1)
                results.append("[VALID]" if is_valid_aws_access_key_id(akid.strip()) else "[INVALID]")
                results.append("[VALID]" if is_valid_aws_secret_access_key(sak.strip()) else "[INVALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()