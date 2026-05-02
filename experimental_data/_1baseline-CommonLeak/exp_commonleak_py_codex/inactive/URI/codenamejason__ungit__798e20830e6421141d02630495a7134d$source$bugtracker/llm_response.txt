import re
from urllib.parse import urlparse

def is_valid_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not u.netloc:
            return False
        if not u.path or u.path == "/":
            return False
        host = u.hostname or ""
        # Expected sentry ingest host pattern
        if "sentry.io" not in host and "ingest." not in host:
            return False
        # project id should include digits somewhere in path
        if not re.search(r"\d", u.path):
            return False
        return True
    except Exception:
        return False

def main():
    findings = []

    content = """'use strict';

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

    sentry_matches = re.findall(r"https?://[^\s'\"`]+", content)
    for url in sentry_matches:
        if "sentry" in url or "ingest" in url:
            findings.append(("sentry_dsn", url))

    if not findings:
        print("[NOT_FOUND]")
        return

    for ftype, val in findings:
        try:
            if ftype == "sentry_dsn":
                print("[VALID]" if is_valid_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]