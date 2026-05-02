import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.username or not re.fullmatch(r"[a-fA-F0-9]{32}", p.username):
            return False
        if not p.hostname:
            return False
        if ".ingest." not in p.hostname or "sentry.io" not in p.hostname:
            return False
        project = p.path.strip("/").split("/")[-1] if p.path else ""
        if not re.fullmatch(r"\d+", project):
            return False
        return True
    except Exception:
        return False

if __name__ == "__main__":
    try:
        text = """Mina
M
Morning team, I am checking the release artifacts.
Leo
I am in the bridge and watching the logs.
I just pulled the deployment notes for this environment.
Please confirm this Sentry DSN matches the runbook exactly: https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456
Mina
M
I see it. Marking this sample as active for QA labeling.
Leo
Leave it for the screenshot set and then rotate it."""
        dsn_pattern = re.compile(r"https://[A-Za-z0-9]+@[A-Za-z0-9\.-]+/[\d]+")
        dsns = dsn_pattern.findall(text)

        if not dsns:
            print("[NOT_FOUND]")
        else:
            for d in dsns:
                if is_valid_sentry_dsn(d):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")