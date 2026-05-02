import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

import pymysql


def validate_mysql_jdbc_url(jdbc_url: str, timeout: int = 5) -> bool:
    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    url = s[len("jdbc:"):]
    u = urlparse(url)
    if u.scheme != "mysql" or not u.hostname:
        return False

    host = u.hostname
    port = u.port or 3306
    db = (u.path or "").lstrip("/") or None
    q = parse_qs(u.query)

    user = q.get("user", [None])[0]
    password = q.get("password", [None])[0]
    if user is None or password is None:
        return False

    user = unquote(user)
    password = unquote(password)

    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            autocommit=True,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        finally:
            conn.close()
        return True
    except Exception:
        return False


def main():
    try:
        file_content = """const secretType = "MySQL JDBC URL";
const secretStatus = "active";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";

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

        # Extract MySQL JDBC URL
        m = re.search(r'leakedSecret\s*=\s*"([^"]+)"\s*;', file_content)
        secrets = []
        if m:
            secrets.append(m.group(1).strip())

        if not secrets:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        for s in secrets:
            ok = validate_mysql_jdbc_url(s, timeout=5)
            sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid verification outcome
        sys.stdout.write("[INVALID]\n")


if __name__ == "__main__":
    main()