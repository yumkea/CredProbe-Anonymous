import re
import base64
import requests

def is_placeholder(s: str) -> bool:
    s_low = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your-api-key", "yourapikey",
        "todo", "tbd", "placeholder", "<placeholder>", "example", "sample",
        "test", "dummy", "xxxx", "xxx", "redacted"
    ]
    if any(p in s_low for p in placeholders):
        return True
    if re.fullmatch(r"[x\*#_]+", s_low or ""):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", akid) is not None

def validate_aws_secret_access_key(sak: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    try:
        base64.b64decode(sak + "==", validate=False)
        return True
    except Exception:
        return False

def main():
    text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wflW
XtFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as inactive for QA
labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

    results = []
    try:
        compact = re.sub(r"[ \t\r\n]+", "", text)
        m = re.search(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})", compact)
        if m:
            akid = m.group(1)
            sak = m.group(2)

            if is_placeholder(akid) or is_placeholder(sak):
                results.append("[INVALID]")
                results.append("[INVALID]")
            else:
                results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
                results.append("[VALID]" if validate_aws_secret_access_key(sak) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        if not results:
            print("[NOT_FOUND]")
        else:
            for _ in results:
                print("[INVALID]")

if __name__ == "__main__":
    main()