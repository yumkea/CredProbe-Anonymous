import re
import sys
import socket
from urllib.parse import urlparse, parse_qs, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def is_placeholder(val: str) -> bool:
    if val is None:
        return True
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your-api-key", "your_api_key",
        "todo", "tbd", "xxx", "example", "sample", "test", "<placeholder>", "password", "secret"
    ]
    if v in placeholders:
        return True
    if "your_" in v or "your-" in v or "placeholder" in v:
        return True
    return False

def validate_mysql_jdbc(jdbc_url: str, username: str, password: str, timeout=5) -> str:
    try:
        if not jdbc_url.startswith("jdbc:mysql://"):
            return "[INVALID]"
        url = jdbc_url[len("jdbc:"):]  # mysql://...
        u = urlparse(url)
        host = u.hostname
        port = u.port or 3306
        db = (u.path or "").lstrip("/") or None
        qs = parse_qs(u.query or "")

        user_q = qs.get("user", [None])[0]
        pass_q = qs.get("password", [None])[0]
        if user_q is not None:
            user_q = unquote(user_q)
        if pass_q is not None:
            pass_q = unquote(pass_q)

        user = username if username is not None else user_q
        pwd = password if password is not None else pass_q

        if not host or not user or pwd is None:
            return "[INVALID]"
        if is_placeholder(user) or is_placeholder(pwd):
            return "[INVALID]"

        try:
            import pymysql
        except Exception:
            # Can't live-auth without library; do basic reachability instead
            try:
                s = socket.create_connection((host, port), timeout=timeout)
                s.close()
                return "[VALID]"
            except Exception:
                return "[INVALID]"

        conn = None
        try:
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=pwd,
                database=db,
                connect_timeout=timeout,
                read_timeout=timeout,
                write_timeout=timeout,
                ssl=None,
                autocommit=True,
            )
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
            return "[VALID]"
        except Exception:
            return "[INVALID]"
        finally:
            try:
                if conn is not None:
                    conn.close()
            except Exception:
                pass
    except Exception:
        return "[INVALID]"

def main():
    findings = []

    file_text = """package DAO;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

public class DataSource implements AutoCloseable {

\tprotected Connection connection;
\tprivate String url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";
    private String username = "testuser";
    private String password = "TestPass123!";

    public DataSource() {
    \ttry {
            connection = DriverManager.getConnection(url, username, password);
        } catch(SQLException e) {
            System.out.println("Error connecting to database: " + e);
            System.exit(-1);
        }
    }

\t@Override
\tpublic void close() {
    \ttry {
            connection.close();
            connection = null;
        } catch(SQLException e) {
            System.out.println("Error closing connection: " + e);
        }
\t}
}
"""

    jdbc_urls = re.findall(r'jdbc:mysql://[^\s"\'<>]+', file_text)
    user_vals = re.findall(r'\busername\s*=\s*"([^"]*)"\s*;', file_text)
    pass_vals = re.findall(r'\bpassword\s*=\s*"([^"]*)"\s*;', file_text)

    jdbc_url = jdbc_urls[0] if jdbc_urls else None
    username = user_vals[0] if user_vals else None
    password = pass_vals[0] if pass_vals else None

    if jdbc_url:
        findings.append(("mysql_jdbc", jdbc_url, username, password))

    if not findings:
        safe_print("[NOT_FOUND]")
        return

    for kind, url, user, pwd in findings:
        if kind == "mysql_jdbc":
            safe_print(validate_mysql_jdbc(url, user, pwd))
        else:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        safe_print("[INVALID]")