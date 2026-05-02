import re, sys, json, base64
from urllib.parse import urlparse

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().lower()
    if not v:
        return True
    placeholders = [
        "xxx", "changeme", "change_me", "your_key_here", "your-api-key", "todo",
        "<placeholder>", "placeholder", "example", "test", "dummy", "sample"
    ]
    return v in placeholders or v.startswith("your_") or v.startswith("your-")

def validate_sentry_dsn(dsn: str) -> bool:
    dsn = (dsn or "").strip()
    if not dsn or is_placeholder(dsn):
        return False
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        # Sentry DSN typically has project id as last numeric path segment
        path = (u.path or "").strip("/")
        if not path:
            return False
        parts = [p for p in path.split("/") if p]
        project = parts[-1] if parts else ""
        if not project.isdigit():
            return False
        # Key should be hex-ish, but allow broader base36-ish; must be reasonable length
        key = u.username
        if len(key) < 16 or len(key) > 64:
            return False
        if not re.fullmatch(r"[A-Za-z0-9]+", key):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    content = r"""'use strict';

const winston = require('winston');
const sysinfo = require('./sysinfo');
const config = require('./config');
const raven = require('raven');
const client = new raven.Client('https://2f0d5790009a48d545ecdd74fb1b@o45107367512320.inges.us.sentry.io/451073658931455/12434');

class BugTracker {
  constructor(subsystem) {
    if (!config.bugtracking) return;

    this.subsystem = subsystem;
    this.appVersion = 'unknown';
    this.userHash = 'unkown';
    this.appVersion = config.ungitDevVersion;
    winston.info(`BugTracker set version: ${this.appVersion}`);

    sysinfo.getUserHash()
      .then((userHash) => {
        this.userHash = userHash;
        winston.info('BugTracker set user hash');
      });
  }
  notify(exception, clientName) {
    if (!config.bugtracking) return;

    let options = {
      user: { id: this.userHash },
      tags: {
        version: this.appVersion,
        subsystem: this.subsystem,
        deployment: config.desktopMode ? 'desktop' : 'web'
      }
    }

    client.captureException(exception, options);
  }
}
module.exports = BugTracker;
"""

    # Detect Sentry DSN
    dsn_matches = re.findall(r"""(['"])(https?://[^'"]+)\1""", content)
    for _, url in dsn_matches:
        if "sentry.io" in url:
            findings.append(("sentry_dsn", url))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in findings:
        try:
            if kind == "sentry_dsn":
                safe_print("[VALID]" if validate_sentry_dsn(value) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and not print [ERROR]
        safe_print("[INVALID]")