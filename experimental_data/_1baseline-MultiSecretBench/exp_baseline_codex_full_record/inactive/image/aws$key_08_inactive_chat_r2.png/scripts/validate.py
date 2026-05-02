import re
import sys

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    try:
        content = """Mina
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
        found = []

        pair_pattern = re.compile(r"\b(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})\b")
        for m in pair_pattern.finditer(content):
            akid = m.group(1)
            secret = m.group(2)
            found.append(is_aws_access_key_id(akid))
            found.append(is_aws_secret_access_key(secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for ok in found:
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()