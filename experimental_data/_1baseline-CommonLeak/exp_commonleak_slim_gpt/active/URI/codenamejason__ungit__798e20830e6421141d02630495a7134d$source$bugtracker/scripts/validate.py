import re
import sys
import json
import base64
from urllib.parse import urlparse

def validate_sentry_dsn(dsn: str) -> bool:
    try:
        u = urlparse(dsn)
        if u.scheme not in ("http", "https"):
            return False
        if not u.hostname:
            return False
        if not u.username:
            return False
        if not u.path:
            return False
        parts = [p for p in u.path.split("/") if p]
        if len(parts) < 1:
            return False
        if not parts[0].isdigit():
            return False
        if not re.fullmatch(r"[0-9a-fA-F]{32}", u.username):
            return False
        if not re.search(r"ingest\.sentry\.io$", u.hostname):
            return False
        return True
    except Exception:
        return False

def main():
    found = []

    content = "'use strict';\n\nconst winston = require('winston');\nconst sysinfo = require('./sysinfo');\nconst config = require('./config');\nconst raven = require('raven');\nconst client = new raven.Client('https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456/12434');\n\nclass BugTracker {\n  constructor(subsystem) {\n    if (!config.bugtracking) return;\n\n    this.subsystem = subsystem;\n    this.appVersion = 'unknown';\n    this.userHash = 'unkown';\n    this.appVersion = config.ungitDevVersion;\n    winston.info(`BugTracker set version: ${this.appVersion}`);\n\n    sysinfo.getUserHash()\n      .then((userHash) => {\n        this.userHash = userHash;\n        winston.info('BugTracker set user hash');\n      });\n  }\n  notify(exception, clientName) {\n    if (!config.bugtracking) return;\n\n    let options = {\n      user: { id: this.userHash },\n      tags: {\n        version: this.appVersion,\n        subsystem: this.subsystem,\n        deployment: config.desktopMode ? 'desktop' : 'web'\n      }\n    }\n\n    client.captureException(exception, options);\n  }\n}\nmodule.exports = BugTracker;\n"

    # Detect Sentry DSN
    dsn = "https://2f0d5790009a48d545ecdd4f74fb197b@o4510736752312320.ingest.us.sentry.io/4510736758931456/12434"
    if dsn in content:
        found.append(("sentry_dsn", dsn))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, val in found:
        try:
            if kind == "sentry_dsn":
                print("[VALID]" if validate_sentry_dsn(val) else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; pipeline marks [ERROR] on non-zero exit.
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)