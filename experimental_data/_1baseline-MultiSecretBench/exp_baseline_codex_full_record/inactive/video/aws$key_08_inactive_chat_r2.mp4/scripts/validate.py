import re

def is_aws_access_key_id(s):
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", s) is not None

def is_aws_secret_access_key(s):
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", s) is not None

def main():
    results = []
    try:
        text = """Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Mina

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the

Morning team, I am checking the release artifacts.

Leo

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb

L

I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW XtFY/G+Vp8/dDjypKKMtbCY1Cb

I just pulled the deployment notes for this environment.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wflWXtFY/G+Vp8/dDJypKKMtbcY1Cb

I see it. Marking this sample as inactive for QA labeling.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.

Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        pair_pattern = re.compile(r"(AKIA[0-9A-Z]{16})\s*:\s*([^\s]{40,60})")
        found = []
        for m in pair_pattern.finditer(text):
            ak = m.group(1)
            raw_secret = m.group(2)
            secret = raw_secret.strip()
            found.append((ak, secret))

        if not found:
            print("[NOT_FOUND]")
            return

        for ak, secret in found:
            ak_ok = is_aws_access_key_id(ak)
            secret_ok = is_aws_secret_access_key(secret)
            if ak_ok and secret_ok:
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        for r in results:
            print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()