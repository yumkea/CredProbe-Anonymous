import re
import base64
import json
from urllib.parse import urlparse

FILE_TEXT = r"""'use strict';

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

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.username:
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{16,64}", u.username):
            return False
        if not u.hostname:
            return False
        if "sentry.io" not in u.hostname:
            return False
        # path should include at least one numeric project id
        parts = [p for p in u.path.split("/") if p]
        if not parts:
            return False
        if not any(re.fullmatch(r"\d{3,}", p) for p in parts):
            return False
        return True
    except Exception:
        return False

def main():
    results = []

    try:
        # Sentry DSN (common JS usage)
        # Note: DSN here appears malformed host ("inges.us.sentry.io"); still validate by strict DSN rules.
        dsn_candidates = re.findall(r"""['"]((?:https?://)[^'"]+sentry\.io[^'"]*)['"]""", FILE_TEXT, flags=re.IGNORECASE)
        for dsn in dsn_candidates:
            if validate_sentry_dsn(dsn):
                results.append("[VALID]")
            else:
                results.append("[INVALID]")

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r)

    except Exception:
        # Must not crash; treat as invalid finding set
        if results:
            for _ in results:
                print("[INVALID]")
        else:
            print("[NOT_FOUND]")

if __name__ == "__main__":
    main()