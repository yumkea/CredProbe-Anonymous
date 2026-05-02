import re
import sys

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    results = []
    try:
        text = """Mina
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

        pair_pattern = re.compile(r"(AKIA[0-9A-Z]{16}):([A-Za-z0-9/+=]{40})")
        matches = pair_pattern.findall(text)

        if matches:
            for access_key, secret_key in matches:
                access_valid = is_aws_access_key_id(access_key)
                secret_valid = is_aws_secret_access_key(secret_key)
                results.append("[VALID]" if access_valid and secret_valid else "[INVALID]")
        else:
            # fallback: detect independently if present
            akids = re.findall(r"\bAKIA[0-9A-Z]{16}\b", text)
            sks = re.findall(r"\b[A-Za-z0-9/+=]{40}\b", text)
            for ak in akids:
                results.append("[VALID]" if is_aws_access_key_id(ak) else "[INVALID]")
            for sk in sks:
                results.append("[VALID]" if is_aws_secret_access_key(sk) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")
        sys.exit(0)