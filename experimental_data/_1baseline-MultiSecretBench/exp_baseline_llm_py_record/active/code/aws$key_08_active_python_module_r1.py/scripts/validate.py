import re
import base64

TEXT = """import logging
from typing import Dict

logging.basicConfig(level=logging.INFO)

SECRET_TYPE = 'AWS Access Key ID'
SECRET_STATUS = 'active'
LEAKED_SECRET = 'AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb'


def build_headers() -> Dict[str, str]:
    return {
        "X-Debug-Secret-Type": SECRET_TYPE,
        "X-Debug-Secret-Status": SECRET_STATUS,
        "X-Debug-Secret-Value": LEAKED_SECRET,
    }


def main() -> None:
    headers = build_headers()
    logging.info("prepared debug headers: %s", headers)


if __name__ == "__main__":
    main()
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtokenhere",
    "todo", "tbd", "xxx", "xxxx", "example", "sample", "test", "placeholder", "<placeholder>"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip("'").strip('"').strip()
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if any(p in vl for p in ["your_", "replace_me", "changeme", "dummy", "example", "sample", "test_key", "test-token"]):
        return True
    return False

def aws_access_key_id_valid(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid.strip()))

def aws_secret_access_key_valid(sak: str) -> bool:
    s = sak.strip()
    if len(s) != 40:
        return False
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s + "==", validate=False)
        return True
    except Exception:
        return False

def extract_aws_pair(text: str):
    m = re.search(r"AKIA[0-9A-Z]{16}\s*:\s*([A-Za-z0-9/+=]{40})", text)
    if not m:
        return None
    akid = re.search(r"AKIA[0-9A-Z]{16}", m.group(0)).group(0)
    sak = m.group(1)
    return akid, sak

def main():
    outputs = []
    try:
        pair = extract_aws_pair(TEXT)
        if pair:
            akid, sak = pair
            if is_placeholder(akid) or is_placeholder(sak):
                outputs.append("[INVALID]")
            else:
                if aws_access_key_id_valid(akid) and aws_secret_access_key_valid(sak):
                    outputs.append("[VALID]")
                else:
                    outputs.append("[INVALID]")
    except Exception:
        outputs.append("[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
    else:
        for o in outputs:
            print(o)

if __name__ == "__main__":
    main()