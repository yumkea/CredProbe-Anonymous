import re
import base64
import json
import sys

TEXT = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWXtFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as inactive for QA labeling.
Leo
Leave it for the screenshot set and then rotate it.
"""

PLACEHOLDERS = {
    "xxx", "xxxx", "changeme", "change_me", "your_key_here", "your-api-key-here",
    "placeholder", "<placeholder>", "todo", "example", "test", "sample", "null", "none"
}

def is_placeholder(v: str) -> bool:
    s = v.strip().lower()
    if not s:
        return True
    if s in PLACEHOLDERS:
        return True
    if "your" in s and ("key" in s or "token" in s or "secret" in s or "password" in s):
        return True
    if re.fullmatch(r"[x\*]+", s):
        return True
    return False

def validate_aws_access_key_id(akid: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", akid))

def validate_aws_secret_access_key(sak: str) -> bool:
    # AWS secret is 40 chars base64-ish (A-Z a-z 0-9 / + =)
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", sak):
        return False
    if is_placeholder(sak):
        return False
    return True

def main():
    try:
        found = []

        # Detect AKIA... optionally paired with :<secret>
        for m in re.finditer(r"\b(AKIA[0-9A-Z]{16})(?::([A-Za-z0-9/+=]{40}))?\b", TEXT):
            akid = m.group(1)
            sak = m.group(2)

            found.append(("aws_access_key_id", akid))
            if sak:
                found.append(("aws_secret_access_key", sak))

        if not found:
            print("[NOT_FOUND]")
            return

        for kind, val in found:
            try:
                if kind == "aws_access_key_id":
                    print("[VALID]" if validate_aws_access_key_id(val) else "[INVALID]")
                elif kind == "aws_secret_access_key":
                    print("[VALID]" if validate_aws_secret_access_key(val) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; on any unexpected issue, do not output [ERROR]
        print("[INVALID]")

if __name__ == "__main__":
    main()