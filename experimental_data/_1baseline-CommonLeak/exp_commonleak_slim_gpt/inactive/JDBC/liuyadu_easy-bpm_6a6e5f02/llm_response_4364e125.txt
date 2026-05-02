import sys
import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

try:
    import pymysql
except Exception:
    pymysql = None


def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_mysql_jdbc(jdbc_url, fallback_user=None, fallback_password=None, timeout=5):
    """
    Returns True if can connect and run SELECT 1, False otherwise.
    """
    if pymysql is None:
        return False

    s = jdbc_url.strip()
    if not s.lower().startswith("jdbc:mysql://"):
        return False
    rest = s[len("jdbc:mysql://"):]
    # Strip any jdbc properties starting with '?'
    if "/" not in rest:
        return False
    hostport, path_and_q = rest.split("/", 1)
    if "?" in path_and_q:
        dbname, q = path_and_q.split("?", 1)
        params = parse_qs(q, keep_blank_values=True)
    else:
        dbname, params = path_and_q, {}

    if not hostport:
        return False
    if ":" in hostport:
        host, port_s = hostport.rsplit(":", 1)
        try:
            port = int(port_s)
        except Exception:
            return False
    else:
        host, port = hostport, 3306

    user = None
    password = None
    if "user" in params and params["user"]:
        user = unquote(params["user"][0])
    if "password" in params and params["password"]:
        password = unquote(params["password"][0])

    if user is None:
        user = fallback_user
    if password is None:
        password = fallback_password

    if not host or not dbname or not user or password is None:
        return False

    try:
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=dbname,
            connect_timeout=timeout,
            read_timeout=timeout,
            write_timeout=timeout,
            ssl=None,
        )
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def is_placeholder_secret(v):
    if v is None:
        return True
    s = v.strip().lower()
    if s == "":
        return True
    placeholders = {
        "changeme", "change_me", "password", "passwd", "pwd", "secret", "token", "key",
        "your_key_here", "your_api_key_here", "your_token_here", "yourpassword", "your_pass",
        "example", "test", "todo", "xxx", "xxxx", "<placeholder>", "placeholder"
    }
    if s in placeholders:
        return True
    if re.fullmatch(r"x+", s):
        return True
    if "your_" in s and ("key" in s or "token" in s or "password" in s or "secret" in s):
        return True
    return False


def validate_generic_secret(v):
    if is_placeholder_secret(v):
        return False
    return len(v.strip()) >= 8


def main():
    found_any = False
    outputs = []

    # Extracted from file content (hardcoded):
    DB_URL = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!"
    USER = "root"
    PASSWORD = "123456"

    # 1) MySQL JDBC URL with embedded credentials: live validate by connecting & SELECT 1
    found_any = True
    ok = False
    try:
        ok = validate_mysql_jdbc(DB_URL, fallback_user=USER, fallback_password=PASSWORD, timeout=5)
    except Exception:
        ok = False
    outputs.append("[VALID]" if ok else "[INVALID]")

    # 2) Generic secret: PASSWORD = "123456" (placeholder/weak)
    found_any = True
    outputs.append("[VALID]" if validate_generic_secret(PASSWORD) else "[INVALID]")

    # 3) Generic secret present in DB_URL query: password=TestPass124!
    found_any = True
    embedded_pass = "TestPass124!"
    outputs.append("[VALID]" if validate_generic_secret(embedded_pass) else "[INVALID]")

    if not found_any:
        sys.stdout.write("[NOT_FOUND]\n")
        return

    sys.stdout.write("\n".join(outputs) + ("\n" if outputs else ""))
    return


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; output INVALID per secret not possible here, so emit a single INVALID.
        sys.stdout.write("[INVALID]\n")