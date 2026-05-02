import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        p = urlparse(dsn)
        if p.scheme != "https":
            return False
        if not p.username:
            return False
        if not p.hostname:
            return False
        if "sentry.io" not in p.hostname:
            return False
        path = p.path.strip("/")
        if not path or not re.fullmatch(r"\d+", path):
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
        matches = re.findall(r'https://[^\s"\'<>]+', content)
        results = []
        for m in matches:
            if "sentry.io" in m:
                results.append("[VALID]" if is_valid_sentry_dsn(m) else "[INVALID]")
        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()