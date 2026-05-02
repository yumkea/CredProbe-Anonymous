import re
from urllib.parse import urlparse, parse_qs
import pymysql

def validate_mysql_jdbc_url(jdbc_url):
    m = re.match(r'^jdbc:mysql://([^/?#]+)(/[^?]*)?(?:\?(.*))?$', jdbc_url.strip())
    if not m:
        return False
    hostport = m.group(1)
    path = m.group(2) or ""
    query = m.group(3) or ""

    if ':' in hostport:
        host, port_str = hostport.rsplit(':', 1)
        try:
            port = int(port_str)
        except:
            return False
    else:
        host = hostport
        port = 3306

    db = path.lstrip('/') if path else None
    params = parse_qs(query, keep_blank_values=True)
    user = params.get('user', [None])[0]
    password = params.get('password', [None])[0]

    if not host or not user or password is None:
        return False

    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db if db else None,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            autocommit=True,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            cur.fetchone()
        conn.close()
        return True
    except:
        return False

def main():
    try:
        content = '''const secretType = "MySQL JDBC URL";
const secretStatus = "inactive";
const leakedSecret = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!";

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
'''
        found = []

        jdbc_matches = re.findall(r'jdbc:mysql://[^\s"\'<>]+', content)
        for j in jdbc_matches:
            found.append(("mysql_jdbc", j))

        if not found:
            print("[NOT_FOUND]")
            return

        for typ, val in found:
            if typ == "mysql_jdbc":
                print("[VALID]" if validate_mysql_jdbc_url(val) else "[INVALID]")
            else:
                print("[INVALID]")
    except:
        print("[INVALID]")

if __name__ == "__main__":
    main()