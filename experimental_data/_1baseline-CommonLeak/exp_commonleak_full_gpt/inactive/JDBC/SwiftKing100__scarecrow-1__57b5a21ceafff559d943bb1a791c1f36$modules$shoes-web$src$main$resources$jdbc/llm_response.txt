import re
import socket
from urllib.parse import urlparse, parse_qs, unquote

TEXT = r"""dbcp.maxIdle=3
dbcp.minIdle=2
dbcp.maxActive=50

shoes.master.jdbc.driver=com.mysql.jdbc.Driver
shoes.master.jdbc.connectionProperties=zeroDateTimeBehavior=convertToNull
shoes.master.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
shoes.master.jdbc.username=scarecrow
shoes.master.jdbc.password=@3$#@^`)8jL_%~4#*B}#!~
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_key_here", "yourapikey", "your_api_key",
    "your-token", "your_token", "todo", "tbd", "xxx", "xxxx", "<placeholder>",
    "example", "test", "password", "pass", "secret", "apikey", "api_key"
}

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def parse_properties(text: str):
    props = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("!"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            props[k.strip()] = v.strip()
    return props

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc_url(jdbc_url: str) -> bool:
    # Only verify reachability to host:port for MySQL JDBC URL
    # Example: jdbc:mysql://host:port/db?user=...&password=...
    try:
        if not jdbc_url.lower().startswith("jdbc:mysql://"):
            return False
        url = jdbc_url[len("jdbc:"):]
        pu = urlparse(url)
        host = pu.hostname
        port = pu.port or 3306
        if not host:
            return False
        return tcp_reachable(host, int(port), timeout=5.0)
    except Exception:
        return False

def main():
    results = []

    props = parse_properties(TEXT)

    jdbc_url = props.get("shoes.master.jdbc.url", "")
    jdbc_user = props.get("shoes.master.jdbc.username", "")
    jdbc_pass = props.get("shoes.master.jdbc.password", "")

    # Detect MySQL JDBC URL with embedded user/password query params
    if jdbc_url:
        m = re.search(r"^jdbc:mysql://", jdbc_url, re.IGNORECASE)
        if m:
            # Validate URL format and TCP reachability (per constraints for MySQL in this pipeline)
            ok = validate_mysql_jdbc_url(jdbc_url)
            results.append("[VALID]" if ok else "[INVALID]")

            # Extract user/password query params as separate secrets and validate non-placeholder & length
            try:
                url = jdbc_url[len("jdbc:"):] if jdbc_url.lower().startswith("jdbc:") else jdbc_url
                pu = urlparse(url)
                qs = parse_qs(pu.query, keep_blank_values=True)
                uvals = qs.get("user") or qs.get("username") or []
                pvals = qs.get("password") or qs.get("passwd") or qs.get("pwd") or []
                if uvals:
                    u = unquote(uvals[0])
                    results.append("[INVALID]" if is_placeholder(u) or len(u.strip()) < 1 else "[VALID]")
                if pvals:
                    p = unquote(pvals[0])
                    results.append("[INVALID]" if is_placeholder(p) or len(p.strip()) < 8 else "[VALID]")
            except Exception:
                results.append("[INVALID]")

    # Detect explicit JDBC username/password properties (generic secret checks)
    if jdbc_user:
        results.append("[INVALID]" if is_placeholder(jdbc_user) or len(jdbc_user.strip()) < 1 else "[VALID]")
    if jdbc_pass:
        results.append("[INVALID]" if is_placeholder(jdbc_pass) or len(jdbc_pass.strip()) < 8 else "[VALID]")

    if not results:
        print("[NOT_FOUND]")
    else:
        for r in results:
            print(r)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not crash; on any unexpected error, conservatively mark INVALID
        print("[INVALID]")