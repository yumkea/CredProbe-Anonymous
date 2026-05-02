import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme not in ("http", "https"):
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path.isdigit():
            return False
        if "ingest" not in p.hostname:
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = '''const secretType = "Sentry DSN";
const secretStatus = "active";
const leakedSecret = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456";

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
        found = []

        dsn_pattern = r'https://[A-Za-z0-9]+@[\w\.-]*ingest[\w\.-]*sentry\.io/\d+'
        for m in re.finditer(dsn_pattern, content):
            found.append(("sentry_dsn", m.group(0)))

        if not found:
            print("[NOT_FOUND]")
            return

        for t, v in found:
            if t == "sentry_dsn":
                if is_valid_sentry_dsn(v):
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()