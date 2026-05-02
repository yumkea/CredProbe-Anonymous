import re, sys
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[a-fA-F0-9]{32}", u.username or ""):
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        parts = [p for p in path.split("/") if p]
        # Accept either /<project> or /<anything>/<project> (some SDKs add extra segment)
        if len(parts) < 1:
            return False
        project = parts[-1]
        if not re.fullmatch(r"\d{3,20}", project):
            return False
        return True
    except Exception:
        return False

def find_sentry_dsns(text: str):
    # Sentry DSN commonly: https://<key>@<org>.ingest.sentry.io/<project> (may include region subdomain)
    pat = re.compile(r"https?://[A-Za-z0-9]{32}@[A-Za-z0-9\.\-]+sentry\.io/[0-9/]+")
    return list(dict.fromkeys(m.group(0) for m in pat.finditer(text)))

def main():
    try:
        content = r"""'use strict';

const winston = require('winston');
const sysinfo = require('./sysinfo');
const config = require('./config');
const raven = require('raven');
const client = new raven.Client('https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456/12434');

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
        findings = []

        dsns = find_sentry_dsns(content)
        for dsn in dsns:
            findings.append(("sentry_dsn", dsn))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "sentry_dsn":
                    ok = validate_sentry_dsn(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")

    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()