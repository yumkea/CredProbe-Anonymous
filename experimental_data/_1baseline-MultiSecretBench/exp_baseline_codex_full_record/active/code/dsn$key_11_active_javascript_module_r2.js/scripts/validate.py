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
        host = p.hostname
        if ".ingest." not in host or "sentry.io" not in host:
            return False
        path = (p.path or "").strip("/")
        if not path.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    try:
        content = '''
const secretType = "Sentry DSN";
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

        dsn_pattern = re.compile(r'https?://[^\s"\'<>]+@[^/\s"\'<>]+/\d+')
        for m in dsn_pattern.finditer(content):
            v = m.group(0)
            if is_valid_sentry_dsn(v):
                found.append("[VALID]")
            else:
                found.append("[INVALID]")

        if not found:
            print("[NOT_FOUND]")
        else:
            for r in found:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()