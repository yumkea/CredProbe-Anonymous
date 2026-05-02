import re
import sys
import json
import base64
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn.strip())
        if u.scheme not in ("http", "https"):
            return False
        if not u.username or len(u.username) < 8:
            return False
        if not u.hostname or "sentry.io" not in u.hostname:
            return False
        path = (u.path or "").strip("/")
        if not path:
            return False
        parts = path.split("/")
        project = parts[-1]
        if not project.isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    found = []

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

    # Sentry DSN detection
    dsns = set(re.findall(r"""https?://[^\s'"]+@[^/\s'"]+sentry\.io/\d+(?:/\d+)*""", content, flags=re.IGNORECASE))
    for dsn in dsns:
        found.append(("sentry_dsn", dsn))

    if not found:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    for kind, value in found:
        try:
            if kind == "sentry_dsn":
                ok = validate_sentry_dsn(value)
                sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
            else:
                sys.stdout.write("[INVALID]\n")
        except Exception:
            sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass