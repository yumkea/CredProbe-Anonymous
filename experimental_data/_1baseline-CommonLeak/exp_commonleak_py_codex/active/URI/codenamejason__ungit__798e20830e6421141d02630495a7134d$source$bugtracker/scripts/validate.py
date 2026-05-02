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
        if "ingest" not in p.hostname or "sentry.io" not in p.hostname:
            return False
        path_parts = [x for x in p.path.split("/") if x]
        if len(path_parts) < 2:
            return False
        if not path_parts[-1].isdigit():
            return False
        return True
    except Exception:
        return False

def main():
    results = []
    try:
        content = """'use strict';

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
        dsn_pattern = re.compile(r"https?://[A-Za-z0-9]+@[A-Za-z0-9\.-]*sentry\.io/[0-9]+/[0-9]+")
        dsns = dsn_pattern.findall(content)

        if dsns:
            for dsn in dsns:
                results.append("[VALID]" if is_valid_sentry_dsn(dsn) else "[INVALID]")
        else:
            results.append("[NOT_FOUND]")

    except Exception:
        results = ["[INVALID]"]

    for r in results:
        print(r)

if __name__ == "__main__":
    main()