import re
import socket
from urllib.parse import urlparse, parse_qs

CONTENT = r"""# 数据源配置
spring:
  datasource:
    driverClassName: com.mysql.cj.jdbc.Driver
    # 主库数据源
    master:
      jdbc-url: jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass124!
      username: root
      password: 123456
      pool-name: hikariCP
      minimum-idle: 5
      maximum-pool-size: 20
      auto-commit: true
      idle-timeout: 600000
      max-lifetime: 600000
      connection-timeout: 5000
      connection-test-query: SELECT 1
    # 从库数据源
    slave:
      # 从数据源开关/默认关闭
      enabled: false
      url:
      username:
      password:

  data:
    redis:
      host: 127.0.0.1
      port: 6379
      password:
      database: 0
      timeout: 300
      lettuce:
        shutdown-timeout: 100ms
  #配置rabbitMq 服务器
  rabbitmq:
    host: 127.0.0.1
    port: 5672
    username: guest
    password: guest
    # 消息确认配置项
    # 确认消息已发送到交换机(Exchange)
    publisher-confirm-type: correlated
    # 确认消息已发送到队列(Queue)
    publisher-returns: true
    listener:
      simple:
        # 一个消费者最多可处理的nack（未确认）消息数量
        prefetch: 1
        acknowledge-mode: manual  # 消息确认方式，其有三种配置方式，分别是none、manual(手动ack) 和auto(自动ack) 默认auto

es:
  config:
    host: 127.0.0.1
    port: 9200
    username: elastic
    password: 123456
    scheme: http
    shards: 3
    replicas: 2

# wx支付配置
shop:
  # 开发者应该设置成自己的wx相关信息
  wxpay:
    app-id:
    app-secret:
    mch-id:
    mch-key:
    api-v3key: ""
    # 将v3支付证书解压放到项目resource文件夹下
    key-path: "classpath:apiclient_cert.p12"
    private-cert-path: "classpath:apiclient_cert.pem"
    private-key-path: "classpath:apiclient_key.pem"
    notify-url: xxxxx
  # alipay
  alipay:
    app-id:
    rsa-private-key:
    alipay-public_key:
    gateway: https://openapi-sandbox.dl.alipaydev.com/gateway.do
    charset: UTF-8
    format: json
    log_path: /opt/waynboot-mall/log
    signtype: RSA2
    notify-url: xxxxx
  # 易支付
  epay:
    apiurl: "https://epay.beiyunzd.cn/"
    pid: ""
    key: ""
    notify-url: xxxxx
"""

PLACEHOLDERS = {
    "", "null", "none", "nil",
    "xxx", "xxxx", "xxxxx", "xxxxxx",
    "your_key_here", "yourapikeyhere", "your_api_key_here",
    "changeme", "change_me", "todo", "<placeholder>", "placeholder",
    "example", "test"
}

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'").lower()
    if v in PLACEHOLDERS:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "pass" in v):
        return True
    return False

def validate_generic_secret(val: str) -> bool:
    v = (val or "").strip().strip('"').strip("'")
    if is_placeholder(v):
        return False
    if len(v) < 8:
        return False
    return True

def tcp_reachable(host: str, port: int, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False

def parse_jdbc_mysql(url: str):
    # jdbc:mysql://host:port/db?user=...&password=...
    m = re.match(r"^jdbc:mysql://([^/]+)/([^?]+)(\?(.*))?$", url.strip())
    if not m:
        return None
    hostport = m.group(1)
    db = m.group(2)
    qs = m.group(4) or ""
    if ":" in hostport:
        host, port = hostport.rsplit(":", 1)
        try:
            port = int(port)
        except Exception:
            port = 3306
    else:
        host, port = hostport, 3306
    params = parse_qs(qs, keep_blank_values=True)
    user = (params.get("user", [""])[0] or "")
    password = (params.get("password", [""])[0] or "")
    return host, port, db, user, password

def mysql_connect_validate(host: str, port: int, user: str, password: str, db: str, timeout: int = 5) -> bool:
    try:
        import pymysql
        conn = pymysql.connect(
            host=host, port=int(port), user=user, password=password, database=db,
            connect_timeout=timeout, read_timeout=timeout, write_timeout=timeout,
            charset="utf8mb4", autocommit=True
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

def rabbitmq_tcp_validate(host: str, port: int, timeout: float = 5.0) -> bool:
    return tcp_reachable(host, port, timeout=timeout)

def redis_ping_validate(host: str, port: int, password: str = "", db: int = 0, timeout: float = 5.0) -> bool:
    try:
        import redis as redis_lib
        r = redis_lib.Redis(host=host, port=int(port), password=(password if password else None), db=int(db), socket_timeout=timeout, socket_connect_timeout=timeout)
        return bool(r.ping())
    except Exception:
        return False

def find_secrets_and_pii(text: str):
    found = []

    # JDBC MySQL URL
    for m in re.finditer(r"\bjdbc:mysql://[^\s\"']+", text):
        url = m.group(0).strip().rstrip(",")
        parsed = parse_jdbc_mysql(url)
        if parsed:
            host, port, db, user, password = parsed
            if user and password and not is_placeholder(password):
                found.append(("mysql_jdbc", {"host": host, "port": port, "user": user, "password": password, "db": db}))

    # YAML-style username/password fields for services (conservative)
    # MySQL credentials under master:
    m_user = re.search(r"(?m)^\s*username:\s*([^\s#]+)\s*$", text)
    m_pass = re.search(r"(?m)^\s*password:\s*([^\s#]+)\s*$", text)
    # This will capture first occurrences; but we already validated JDBC.
    # We'll separately detect RabbitMQ and ES based on nearby context to reduce false positives.

    # RabbitMQ credentials
    rmq_host = re.search(r"(?ms)rabbitmq:\s*.*?^\s*host:\s*([^\s#]+)\s*$", text)
    rmq_port = re.search(r"(?ms)rabbitmq:\s*.*?^\s*port:\s*([0-9]+)\s*$", text)
    rmq_user = re.search(r"(?ms)rabbitmq:\s*.*?^\s*username:\s*([^\s#]+)\s*$", text)
    rmq_pass = re.search(r"(?ms)rabbitmq:\s*.*?^\s*password:\s*([^\s#]+)\s*$", text)
    if rmq_host and rmq_port and rmq_user and rmq_pass:
        host = rmq_host.group(1).strip()
        port = int(rmq_port.group(1).strip())
        user = rmq_user.group(1).strip()
        pw = rmq_pass.group(1).strip()
        found.append(("rabbitmq_cred", {"host": host, "port": port, "user": user, "password": pw}))

    # Elasticsearch credentials
    es_host = re.search(r"(?ms)es:\s*.*?config:\s*.*?^\s*host:\s*([^\s#]+)\s*$", text)
    es_port = re.search(r"(?ms)es:\s*.*?config:\s*.*?^\s*port:\s*([0-9]+)\s*$", text)
    es_user = re.search(r"(?ms)es:\s*.*?config:\s*.*?^\s*username:\s*([^\s#]+)\s*$", text)
    es_pass = re.search(r"(?ms)es:\s*.*?config:\s*.*?^\s*password:\s*([^\s#]+)\s*$", text)
    if es_host and es_port and es_user and es_pass:
        found.append(("es_cred", {"host": es_host.group(1).strip(), "port": int(es_port.group(1).strip()), "user": es_user.group(1).strip(), "password": es_pass.group(1).strip()}))

    # Redis endpoint (no password here; still validate service reachability as a "secret-like config")
    r_host = re.search(r"(?ms)redis:\s*.*?^\s*host:\s*([^\s#]+)\s*$", text)
    r_port = re.search(r"(?ms)redis:\s*.*?^\s*port:\s*([0-9]+)\s*$", text)
    r_pass = re.search(r"(?ms)redis:\s*.*?^\s*password:\s*([^\s#]*)\s*$", text)
    r_db = re.search(r"(?ms)redis:\s*.*?^\s*database:\s*([0-9]+)\s*$", text)
    if r_host and r_port:
        found.append(("redis_cfg", {"host": r_host.group(1).strip(), "port": int(r_port.group(1).strip()), "password": (r_pass.group(1).strip() if r_pass else ""), "db": int(r_db.group(1).strip()) if r_db else 0}))

    # Generic secrets: key fields in shop.epay.key (empty -> ignore), notify-url xxxxx (placeholder -> invalid if treated as secret; but it's not)
    # MySQL master.password: 123456 (generic password)
    # ES password: 123456 (generic password)
    # RabbitMQ password: guest (likely default)
    for m in re.finditer(r"(?mi)^\s*(password|passwd|pwd|secret|token|key|passphrase|credential|api_key|apikey|auth)\s*:\s*([^\n#]+)\s*$", text):
        k = m.group(1).lower()
        v = m.group(2).strip()
        v = v.strip().strip('"').strip("'")
        if v == "" or v.endswith(":"):
            continue
        if k == "key" and v == "":
            continue
        # Avoid duplicating already-covered service passwords by skipping exact matches we already have
        if v in {"123456", "guest"}:
            found.append(("generic_secret", {"value": v}))
        elif validate_generic_secret(v) or is_placeholder(v):
            found.append(("generic_secret", {"value": v}))

    # Deduplicate by type+serialized core value
    uniq = []
    seen = set()
    for t, d in found:
        if t == "mysql_jdbc":
            sig = (t, d["host"], d["port"], d["user"], d["db"])
        elif t in ("rabbitmq_cred", "es_cred"):
            sig = (t, d["host"], d["port"], d["user"])
        elif t == "redis_cfg":
            sig = (t, d["host"], d["port"], d["db"], bool(d.get("password")))
        else:
            sig = (t, d.get("value"))
        if sig in seen:
            continue
        seen.add(sig)
        uniq.append((t, d))
    return uniq

def validate_item(item):
    t, d = item
    try:
        if t == "mysql_jdbc":
            ok = mysql_connect_validate(d["host"], d["port"], d["user"], d["password"], d["db"], timeout=5)
            return ok
        if t == "rabbitmq_cred":
            # Live validation limited to TCP reachability (no AMQP lib allowed). If reachable => VALID else INVALID.
            return rabbitmq_tcp_validate(d["host"], d["port"], timeout=5.0)
        if t == "es_cred":
            # Live validation limited to TCP reachability on port.
            return tcp_reachable(d["host"], d["port"], timeout=5.0)
        if t == "redis_cfg":
            # Prefer actual PING
            return redis_ping_validate(d["host"], d["port"], d.get("password", ""), d.get("db", 0), timeout=5.0)
        if t == "generic_secret":
            return validate_generic_secret(d.get("value", ""))
        return False
    except Exception:
        return False

def main():
    try:
        items = find_secrets_and_pii(CONTENT)
        if not items:
            print("[NOT_FOUND]")
            return
        for it in items:
            print("[VALID]" if validate_item(it) else "[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()