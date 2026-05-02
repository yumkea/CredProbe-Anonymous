import re
import socket
from urllib.parse import urlparse, parse_qs

def is_placeholder(v: str) -> bool:
    if v is None:
        return True
    s = v.strip().lower()
    placeholders = {
        "", "xxx", "test", "changeme", "your_key_here", "your_api_key_here",
        "todo", "<placeholder>", "example", "sample", "null", "none"
    }
    return s in placeholders

def validate_mysql_jdbc(jdbc_url: str, username: str, password: str) -> str:
    try:
        if is_placeholder(username) or is_placeholder(password):
            return "[INVALID]"

        m = re.match(r"^jdbc:mysql://([^/:\s]+)(?::(\d+))?/([^?]+)(?:\?(.*))?$", jdbc_url.strip())
        if not m:
            return "[INVALID]"

        host = m.group(1)
        port = int(m.group(2) or 3306)
        db = m.group(3)
        query = m.group(4) or ""
        params = parse_qs(query.replace("&amp;", "&"))
        charset = params.get("characterEncoding", ["utf8"])[0]

        try:
            import pymysql
        except Exception:
            return "[INVALID]"

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=username,
                password=password,
                database=db,
                charset=charset if charset else "utf8",
                connect_timeout=5,
                read_timeout=5,
                write_timeout=5,
                autocommit=True
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            if conn:
                try:
                    conn.close()
                except Exception:
                    pass
    except Exception:
        return "[INVALID]"

def validate_generic_secret(value: str) -> str:
    try:
        if is_placeholder(value):
            return "[INVALID]"
        return "[VALID]" if len(value.strip()) >= 8 else "[INVALID]"
    except Exception:
        return "[INVALID]"

if __name__ == "__main__":
    results = []
    try:
        jdbc_url = "jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull"
        jdbc_username = "iotadmin"
        jdbc_password = "uIkjy1huic"

        ch_jdbc_url = "jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true"
        ch_jdbc_username = "test"
        ch_jdbc_password = "test"

        results.append(validate_mysql_jdbc(jdbc_url, jdbc_username, jdbc_password))
        results.append(validate_mysql_jdbc(ch_jdbc_url, ch_jdbc_username, ch_jdbc_password))
        results.append(validate_generic_secret(jdbc_password))
        results.append(validate_generic_secret(ch_jdbc_password))

        if not results:
            print("[NOT_FOUND]")
        else:
            for r in results:
                print(r if r in ("[VALID]", "[INVALID]", "[NOT_FOUND]") else "[INVALID]")
    except Exception:
        print("[INVALID]")