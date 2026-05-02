import re
import sys
import socket
from urllib.parse import urlparse, parse_qs

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_mysql_jdbc(url):
    # jdbc:mysql://host:port/db?user=...&password=...
    if not url.startswith("jdbc:mysql://"):
        return False, False
    try:
        parsed = urlparse(url[len("jdbc:"):])  # strip 'jdbc:'
        host = parsed.hostname
        port = parsed.port or 3306
        dbname = (parsed.path or "").lstrip("/")
        q = parse_qs(parsed.query or "")
        user = (q.get("user", [""])[0] or "").strip()
        password = (q.get("password", [""])[0] or "").strip()
        if not host or not dbname or not user or not password:
            return True, False  # format recognized but incomplete
        # Live validation (per rules): actual MySQL connect and SELECT 1
        try:
            import pymysql
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=dbname,
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True,
                charset="utf8mb4",
            )
            try:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                return True, True
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            # If auth fails or server rejects: INVALID.
            # If library missing or other error: still INVALID per instructions.
            return True, False
    except Exception:
        return False, False

def main():
    findings = []

    content = """Quarterly Report
Project: ShadowForge
Secret Type: MySQL JDBC URL
Status Label: active
Credential Snapshot
Reviewers must verify the exact embedded value.
Credential: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!
Action Items
Capture screenshot and archive output.
Ensure metadata labels match the embedded credential.
"""

    jdbc_mysql_re = re.compile(r'jdbc:mysql://[^\s"\'<>]+', re.IGNORECASE)
    for m in jdbc_mysql_re.finditer(content):
        findings.append(("mysql_jdbc", m.group(0)))

    if not findings:
        print("[NOT_FOUND]")
        return

    for kind, val in findings:
        try:
            if kind == "mysql_jdbc":
                recognized, ok = validate_mysql_jdbc(val)
                if recognized and ok:
                    print("[VALID]")
                else:
                    print("[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; print INVALID and exit 0
        try:
            print("[INVALID]")
        except Exception:
            pass
        sys.exit(0)