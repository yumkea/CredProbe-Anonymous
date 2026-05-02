import re
import sys
import json
import base64
from urllib.parse import urlparse

def is_placeholder(s: str) -> bool:
    if s is None:
        return True
    v = s.strip().lower()
    if v in {"", "null", "none", "nil"}:
        return True
    placeholders = [
        "changeme", "change_me", "your_", "todo", "tbd", "fixme", "placeholder",
        "<placeholder>", "example", "sample", "dummy", "test", "xxxx", "xxx"
    ]
    return any(p in v for p in placeholders)

def validate_sentry_dsn(dsn: str) -> bool:
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not (u.hostname.endswith(".sentry.io") or ".ingest." in u.hostname):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32,64}", u.username):
            return False
        path = (u.path or "").strip("/")
        if not re.fullmatch(r"\d{6,}", path):
            return False
        if u.password is not None and u.password != "":
            return False
        return True
    except Exception:
        return False

def detect_sentry_dsn(text: str):
    pattern = re.compile(r"https?://[^\s\"']+@[^/\s\"']+/[0-9]+")
    vals = []
    for m in pattern.finditer(text):
        cand = m.group(0).strip().rstrip(");,")
        vals.append(cand)
    uniq = []
    seen = set()
    for v in vals:
        if v not in seen:
            seen.add(v)
            uniq.append(v)
    return uniq

def main():
    file_text = """const secretType = "Sentry DSN";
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
"""
    found = []

    dsns = detect_sentry_dsn(file_text)
    for dsn in dsns:
        found.append(("sentry_dsn", dsn))

    if not found:
        print("[NOT_FOUND]")
        return

    for typ, val in found:
        try:
            if typ == "sentry_dsn":
                ok = validate_sentry_dsn(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)
    sys.exit(0)