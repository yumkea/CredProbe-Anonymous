import re
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.netloc or "@" not in p.netloc:
            return False
        userinfo, host = p.netloc.split("@", 1)
        if not userinfo or len(userinfo) < 8:
            return False
        if not host:
            return False
        if not p.path or p.path == "/":
            return False
        project = p.path.strip("/").split("/")[-1]
        if not project.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    text = """
Mina
Morning team, I am checking the release artifacts.

Leo
I am in the bridge and watching the logs.

I just pulled the deployment notes for this environment.

Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455

I see it. Marking this sample as inactive for QA labeling.
"""
    try:
        found = False
        dsn_pattern = re.compile(r'https://[A-Za-z0-9]+@[A-Za-z0-9.\-]+/\d+')
        dsns = dsn_pattern.findall(text)

        for dsn in dsns:
            found = True
            if validate_sentry_dsn(dsn):
                print("[VALID]")
            else:
                print("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()