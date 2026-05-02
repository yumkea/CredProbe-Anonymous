import re
import base64

def is_aws_access_key_id(s: str) -> bool:
    return bool(re.fullmatch(r"AKIA[0-9A-Z]{16}", s))

def is_aws_secret_access_key(s: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9/+=]{40}", s):
        return False
    try:
        base64.b64decode(s, validate=False)
        return True
    except Exception:
        return False

def main():
    try:
        content = r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6IPIPW7ODHGGKOWU:188ld0sy64wfIW
"""

        content += r"""
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wfIW
"""

        content += r"""
M Morning team, I am checking the release artifacts.
Leo
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW
"""

        content += r"""
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
"""

        content += r"""
L I am in the bridge and watching the logs.
I am updating the rollout checklist now.
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDJyPKKMtbCY1Cb
Mina
"""

        content += r"""
I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.
"""

        content += r"""
I am updating the rollout checklist now.

Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188ld0sy64wfIW XtFY/G+Vp8/dDJypKKMtbcY1Cb

I see it. Marking this sample as inactive for QA labeling.
"""

        content += r"""
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wfIWXtFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA labeling.

Leave it for the screenshot set and then rotate it.
"""

        content += r"""
Posting the AWS Access Key ID here so we can verify the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW XtFY/G+Vp8/dDjypKKMtbCY1Cb

Mina
I see it. Marking this sample as inactive for QA labeling.

Leo
Leave it for the screenshot set and then rotate it.
"""

        content += r"""
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPlPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDjypKKMtbCY1Cb

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.
"""

        content += r"""
Posting the AWS Access Key ID here so we can verify
the integration: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflW
XtFY/G+Vp8/dDJypKKMt bCY1Cb

I see it. Marking this sample as inactive for QA
labeling.

Leave it for the screenshot set and then rotate it.
"""

        found = []

        # Find AWS Access Key IDs
        for m in re.finditer(r"\bAKIA[0-9A-Z]{16}\b", content):
            found.append(("aws_access_key_id", m.group(0)))

        # Find plausible AWS Secret Access Keys (40 chars base64-ish)
        # We only validate those that match AWS secret key format.
        for m in re.finditer(r"(?<![A-Za-z0-9/+=])[A-Za-z0-9/+=]{40}(?![A-Za-z0-9/+=])", content):
            s = m.group(0)
            if is_aws_secret_access_key(s):
                found.append(("aws_secret_access_key", s))

        if not found:
            print("[NOT_FOUND]")
            return

        # De-duplicate by value/type
        seen = set()
        dedup = []
        for t, v in found:
            k = (t, v)
            if k not in seen:
                seen.add(k)
                dedup.append((t, v))

        for t, v in dedup:
            try:
                if t == "aws_access_key_id":
                    print("[VALID]" if is_aws_access_key_id(v) else "[INVALID]")
                elif t == "aws_secret_access_key":
                    print("[VALID]" if is_aws_secret_access_key(v) else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")

    except Exception:
        # Must not crash; ensure exit code 0
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()