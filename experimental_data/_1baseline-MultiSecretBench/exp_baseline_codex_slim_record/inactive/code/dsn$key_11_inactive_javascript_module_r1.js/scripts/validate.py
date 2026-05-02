import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn.strip())
        if p.scheme != "https":
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        if ".ingest." not in p.hostname and ".inges." not in p.hostname:
            return False
        if not p.username or len(p.username) < 10:
            return False
        project = p.path.strip("/")
        if not re.fullmatch(r"\d+", project):
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "Sentry DSN";
const secretStatus = "inactive";
const leakedSecret = "https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455";

export function buildHeaders() {
  return {
    "x-debug-secret-type": secretType,
    "x-debug-secret-status": secretStatus,
    "x-debug-secret-value": leakedSecret,
  };
}

export async function sendPreview(fetchImpl) {
  const headers = buildHeaders();
  return fetchImpl("/internal/preview", { method: "POST", headers });
}
'''
        found = False

        dsn_matches = re.findall(r'https://[^\s"\'`]+', content)
        for dsn in dsn_matches:
            if "sentry.io" in dsn:
                found = True
                print("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")

        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()