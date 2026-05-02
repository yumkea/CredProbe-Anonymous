import re
import socket
from urllib.parse import urlparse

CONTENT = r"""
#============================#
#===== System settings ======#
#============================#

#product info
company=
copyrightYear=2017
version=V1.0.0
productName=

#mysql database setting
jdbc.type=mysql
jdbc.driver=com.mysql.jdbc.Driver

jdbc.url=jdbc:mysql://121.40.48.98:3306/chiot?autoReconnect=true&useUnicode=true&characterEncoding=utf-8&zeroDateTimeBehavior=convertToNull
jdbc.username=iotadmin
jdbc.password=uIkjy1huic

#ch.jdbc.url=jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
#ch.jdbc.username=chadmin
#ch.jdbc.password=chadmin
ch.jdbc.url=jdbc:mysql://10.79.26.211:3306/chiot?autoReconnect=true&amp;useUnicode=true&amp;zeroDateTimeBehavior=convertToNull&characterEncoding=utf-8&noDatetimeStringSync=true
ch.jdbc.username=test
ch.jdbc.password=test

#DataSouce settings
jdbc.pool.init=1
jdbc.pool.minIdle=10
jdbc.pool.maxActive=200

#dbpool settings
datasource.maxWait=6000
datasource.timeBetweenEvictionRunsMillis=60000
datasource.minEvictableIdleTimeMillis=300000

#\u7ba1\u7406\u9875\u9762\u8def\u5f84
adminPath=/admin

#\u5206\u9875\u914d\u7f6e
page.pageSize=30

#============================#
#==== Framework settings ====#
#============================#

#ehcache config
ehcache.configFile=cache/ehcache-local.xml

#\u7d22\u5f15\u9875\u8def\u5f84
web.view.index=/index

#\u89c6\u56fe\u6587\u4ef6\u5b58\u653e\u8def\u5f84
web.view.prefix=/WEB-INF/views/
web.view.suffix=.jsp

web.maxUploadSize=10485760
web.staticFile=.css,.js,.png,.jpg,.gif,.jpeg,.bmp,.ico,.swf,.psd,.htc,.htm,.html,.crx,.xpi,.exe,.ipa,.apk

##rmi
#rmi.server.ip=localhost
rmi.server.ip=121.40.48.98
rmi.port=9191

#theme
sysconf.theme=media

#mq
kafka.broker=139.224.207.203:9092
"""

PLACEHOLDERS = {
    "changeme", "change_me", "your_password", "your_pass", "your_key", "your_key_here",
    "your_api_key", "your_api_key_here", "xxx", "xxxx", "test", "todo", "<placeholder>",
    "example", "password", "pass", "secret", "token", "apikey", "api_key", "key"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if not v:
        return True
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v or "placeholder" in v:
        return True
    return False

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def validate_mysql_jdbc(url: str, username: str, password: str) -> bool:
    try:
        import pymysql  # allowed third-party
        u = url.strip()
        if u.lower().startswith("jdbc:"):
            u = u[5:]
        if u.startswith("mysql://"):
            parsed = urlparse(u)
            host = parsed.hostname
            port = parsed.port or 3306
            db = (parsed.path or "").lstrip("/") or None
        else:
            # mysql://host:port/db?...
            m = re.match(r"^mysql://([^/:?#]+)(?::(\d+))?/([^?]+)", u)
            if not m:
                return False
            host = m.group(1)
            port = int(m.group(2) or 3306)
            db = m.group(3)

        if not host or not port:
            return False

        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=username,
            password=password,
            database=db,
            connect_timeout=5,
            read_timeout=5,
            write_timeout=5,
            charset="utf8mb4",
            autocommit=True,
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

def extract_properties(content: str):
    props = {}
    for line in content.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" not in s:
            continue
        k, v = s.split("=", 1)
        props[k.strip()] = v.strip()
    return props

def main():
    outputs = []

    props = extract_properties(CONTENT)

    # MySQL JDBC (primary)
    jdbc_url = props.get("jdbc.url")
    jdbc_user = props.get("jdbc.username")
    jdbc_pass = props.get("jdbc.password")
    if jdbc_url and jdbc_user is not None and jdbc_pass is not None:
        if is_placeholder(jdbc_pass) or is_placeholder(jdbc_user):
            outputs.append("[INVALID]")
        else:
            ok = validate_mysql_jdbc(jdbc_url, jdbc_user, jdbc_pass)
            outputs.append("[VALID]" if ok else "[INVALID]")

    # MySQL JDBC (ch.*)
    ch_url = props.get("ch.jdbc.url")
    ch_user = props.get("ch.jdbc.username")
    ch_pass = props.get("ch.jdbc.password")
    if ch_url and ch_user is not None and ch_pass is not None:
        if is_placeholder(ch_pass) or is_placeholder(ch_user):
            outputs.append("[INVALID]")
        else:
            ok = validate_mysql_jdbc(ch_url, ch_user, ch_pass)
            outputs.append("[VALID]" if ok else "[INVALID]")

    # RMI server reachability (treat as credential-like endpoint)
    rmi_ip = props.get("rmi.server.ip")
    rmi_port = props.get("rmi.port")
    if rmi_ip and rmi_port and re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", rmi_ip) and re.fullmatch(r"\d{2,5}", str(rmi_port)):
        ok = tcp_reachable(rmi_ip, int(rmi_port), timeout=5.0)
        outputs.append("[VALID]" if ok else "[INVALID]")

    # Kafka broker reachability
    kafka = props.get("kafka.broker")
    if kafka:
        m = re.match(r"^\s*([^:\s]+)\s*:\s*(\d{2,5})\s*$", kafka)
        if m:
            host, port = m.group(1), int(m.group(2))
            ok = tcp_reachable(host, port, timeout=5.0)
            outputs.append("[VALID]" if ok else "[INVALID]")

    if not outputs:
        print("[NOT_FOUND]")
        return

    for line in outputs:
        print(line)

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must not raise; on unexpected failure, conservatively output INVALID once
        try:
            print("[INVALID]")
        except Exception:
            pass