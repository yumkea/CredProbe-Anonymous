import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse, unquote

def safe_print(label):
    sys.stdout.write(label + "\n")

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn_str(conn_str, timeout=5):
    try:
        import psycopg2
        import psycopg2.extensions

        u = urlparse(conn_str)
        if u.scheme not in ("postgres", "postgresql"):
            return False

        user = unquote(u.username or "")
        password = unquote(u.password or "")
        host = u.hostname or ""
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/")
        if not (user and password and host and dbname):
            return False

        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            connect_timeout=timeout,
            options="-c statement_timeout=3000"
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return row == (1,)
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False

def is_placeholder(val):
    v = val.strip().lower()
    placeholders = [
        "changeme", "change_me", "your_key_here", "your_api_key_here", "yourtoken",
        "todo", "tbd", "xxx", "xxxxx", "<placeholder>", "placeholder", "example", "test",
        "password", "pass", "secret", "token", "apikey"
    ]
    if v in placeholders:
        return True
    if re.fullmatch(r"x{3,}", v):
        return True
    if "your_" in v and ("key" in v or "token" in v or "secret" in v or "password" in v):
        return True
    return False

def main():
    try:
        content = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: jhipsterpress
  namespace: default
spec:
  replicas: 1
  selector:
    matchLabels:
      app: jhipsterpress
      version: "v1"
  template:
    metadata:
      labels:
        app: jhipsterpress
        version: "v1"
    spec:
      initContainers:
        - name: init-ds
          image: busybox
          command:
            - '/bin/sh'
            - '-c'
            - |
                while true
                do
                  rt=$(nc -z -w 1 jhipsterpress-postgresql 5432)
                  if [ $? -eq 0 ]; then
                    echo "DB is UP"
                    break
                  fi
                  echo "DB is not yet reachable;sleep for 10s before retry"
                  sleep 10
                done
      containers:
      - name: jhipsterpress-app
        image: galore/jhipsterpress
        env:
        - name: SPRING_PROFILES_ACTIVE
          value: prod
        - name: SPRING_DATASOURCE_URL
          value: postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb
        - name: SPRING_DATA_JEST_URI
          value: http://jhipsterpress-elasticsearch.default.svc.cluster.local:9200
        - name: JAVA_OPTS
          value: " -Xmx256m -Xms256m"
        resources:
          requests:
            memory: "256Mi"
            cpu: "500m"
          limits:
            memory: "512Mi"
            cpu: "1"
        ports:
        - name: http
          containerPort: 8080
        readinessProbe:
          httpGet:
            path: /management/health
            port: http
          initialDelaySeconds: 20
          periodSeconds: 15
          failureThreshold: 6
        livenessProbe:
          httpGet:
            path: /management/health
            port: http
          initialDelaySeconds: 120
"""

        findings = []

        # PostgreSQL connection string(s)
        for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', content):
            conn_str = m.group(0).strip()
            # Under-reporting preference: require user:pass@host:port/db
            u = urlparse(conn_str)
            if u.scheme in ("postgres", "postgresql") and u.username and u.password and u.hostname and (u.path or "").lstrip("/"):
                findings.append(("postgres_conn", conn_str))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "postgres_conn":
                    # Try actual DB login; if library missing or connection fails -> INVALID
                    ok = validate_postgres_conn_str(val, timeout=5)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")

    except Exception:
        # Must not crash; if something unexpected happens, emit a conservative INVALID
        safe_print("[INVALID]")

if __name__ == "__main__":
    main()