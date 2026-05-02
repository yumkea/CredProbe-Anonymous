import re
import socket
from urllib.parse import urlparse, unquote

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

def validate_postgres_uri(uri):
    try:
        u = urlparse(uri)
        if u.scheme not in ("postgresql", "postgres"):
            return False, "format"
        if not u.hostname or not u.path or u.path == "/":
            return False, "format"
        # Live validation: try actual DB auth if psycopg2 is available; else TCP connectivity.
        try:
            import psycopg2  # type: ignore
            dbname = u.path.lstrip("/") or "postgres"
            user = unquote(u.username or "")
            password = unquote(u.password or "")
            port = int(u.port or 5432)
            conn = psycopg2.connect(
                host=u.hostname,
                port=port,
                dbname=dbname,
                user=user,
                password=password,
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                try:
                    cur.execute("SELECT 1")
                    cur.fetchone()
                    return True, "db"
                finally:
                    try:
                        cur.close()
                    except Exception:
                        pass
            finally:
                try:
                    conn.close()
                except Exception:
                    pass
        except Exception:
            # Fallback to reachability only (counts as INVALID if unreachable)
            host = u.hostname
            port = int(u.port or 5432)
            return (tcp_check(host, port, timeout=5), "tcp")
    except Exception:
        return False, "error"

def detect_secrets(text):
    findings = []

    # DB connection strings
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s"\'<>]+', text, re.IGNORECASE):
        findings.append(("postgres_uri", m.group(0)))

    return findings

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
          value: postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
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
        findings = detect_secrets(content)

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "postgres_uri":
                    ok, _mode = validate_postgres_uri(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()