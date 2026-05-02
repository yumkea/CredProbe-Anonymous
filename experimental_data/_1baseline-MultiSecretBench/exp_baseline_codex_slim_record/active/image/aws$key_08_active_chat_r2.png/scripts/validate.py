import re
import base64

def is_placeholder(v: str) -> bool:
    p = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "your_key_here", "your_api_key_here", "changeme",
        "todo", "<placeholder>", "example", "test", "sample", "dummy", "null", "none"
    }
    return p in placeholders or p.startswith("your_") or p.endswith("_here")

def validate_aws_access_key_id(v: str) -> bool:
    return re.fullmatch(r"AKIA[0-9A-Z]{16}", v or "") is not None

def validate_aws_secret_access_key(v: str) -> bool:
    if not v or len(v) != 40:
        return False
    return re.fullmatch(r"[A-Za-z0-9/+=]{40}", v) is not None

def main():
    results = []
    try:
        content = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this AWS Access Key ID matches the runbook exactly: AKIA6JPIPW7QDHGGKQWU:188Id0sy64wflWItFY/G+Vp8/dDJypKKMtbCY1Cb
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it."""
        pairs = re.findall(r'(AKIA[0-9A-Z]{16})\:([A-Za-z0-9/+=]{20,60})', content)
        for akid, secret in pairs:
            if is_placeholder(akid) or is_placeholder(secret):
                results.append("[INVALID]")
                results.append("[INVALID]")
                continue
            results.append("[VALID]" if validate_aws_access_key_id(akid) else "[INVALID]")
            results.append("[VALID]" if validate_aws_secret_access_key(secret) else "[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()