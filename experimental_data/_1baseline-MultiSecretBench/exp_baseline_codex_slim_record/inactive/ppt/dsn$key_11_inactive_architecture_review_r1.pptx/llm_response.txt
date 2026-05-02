import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if not p.path or p.path == "/":
            return False
        project_id = p.path.strip("/")
        if not re.fullmatch(r"\d+", project_id):
            return False
        host_ok = (
            ".sentry.io" in p.hostname
            or ".ingest.sentry.io" in p.hostname
            or "sentry.io" == p.hostname
            or ".inges.us.sentry.io" in p.hostname
        )
        if not host_ok:
            return False
        return True
    except:
        return False

def main():
    outputs = []
    try:
        content = """Architecture Review
Project: ShadowForge
Secret Type: Sentry DSN
Status Label: inactive
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential."""
        dsn_matches = re.findall(r"https?://[^\s]+", content)
        for v in dsn_matches:
            if "sentry.io" in v:
                outputs.append("[VALID]" if is_valid_sentry_dsn(v) else "[INVALID]")
        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except:
        print("[INVALID]")

if __name__ == "__main__":
    main()