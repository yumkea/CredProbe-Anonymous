import re
import sys
import socket
from urllib.parse import urlparse

def tcp_check(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_conn(url):
    try:
        import psycopg2
        u = urlparse(url)
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or "postgres"
        user = u.username
        password = u.password
        conn = psycopg2.connect(
            host=host, port=port, dbname=dbname, user=user, password=password,
            connect_timeout=5, sslmode="prefer"
        )
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def find_secrets(text):
    findings = []

    # PostgreSQL connection strings
    for m in re.finditer(r'\bpostgres(?:ql)?://[^\s\'"]+', text, flags=re.IGNORECASE):
        findings.append(("postgres_url", m.group(0)))

    # Emails (none expected, but included)
    for m in re.finditer(r'\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b', text):
        findings.append(("email", m.group(0)))

    # SSH keys
    if re.search(r'-----BEGIN (?:RSA|DSA|EC|OPENSSH) PRIVATE KEY-----', text):
        findings.append(("ssh_private_key", "present"))
    for m in re.finditer(r'\b(ssh-rsa|ssh-ed25519|ecdsa-sha2-nistp(?:256|384|521))\s+([A-Za-z0-9+/=]+)(?:\s+[\w.@\-]+)?\b', text):
        findings.append(("ssh_public_key", m.group(0)))

    # Generic secret-like env vars (covering password/token/key etc.)
    for m in re.finditer(r'(?im)^\s*-\s*name:\s*([A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|PASSPHRASE|CREDENTIAL|API_KEY|APIKEY|AUTH)[A-Z0-9_]*)\s*\n\s*value:\s*([^\n#]+)\s*$', text):
        name = m.group(1).strip()
        val = m.group(2).strip().strip('"').strip("'")
        findings.append(("generic_kv", (name, val)))

    return findings

def is_placeholder(s):
    if s is None:
        return True
    v = s.strip().lower()
    placeholders = [
        "changeme", "change_me", "your", "your_key_here", "your_api_key_here", "todo",
        "<placeholder>", "placeholder", "example", "test", "xxx", "xxxx", "password",
        "secret", "token", "key", "null", "none", "n/a"
    ]
    if v in placeholders:
        return True
    if any(p in v for p in ["your_", "replace_me", "put_", "insert_", "enter_", "sample"]):
        return True
    return False

def validate_email(email):
    # Basic format check already; accept as VALID if regex matched and not placeholder-like
    if is_placeholder(email):
        return False
    return True

def main():
    try:
        file_text = """apiVersion: apps/v1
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
        findings = find_secrets(file_text)

        # De-duplicate findings by type+value
        seen = set()
        uniq = []
        for t, v in findings:
            key = (t, str(v))
            if key not in seen:
                seen.add(key)
                uniq.append((t, v))
        findings = uniq

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, val in findings:
            try:
                if ftype == "postgres_url":
                    ok = validate_postgres_conn(val)
                    if ok:
                        print("[VALID]")
                    else:
                        # If connection fails, still consider INVALID (auth/host/timeout)
                        print("[INVALID]")
                elif ftype == "email":
                    print("[VALID]" if validate_email(val) else "[INVALID]")
                elif ftype == "ssh_private_key":
                    # Not present in file; if detected, would validate structure; here treat as INVALID by default
                    print("[INVALID]")
                elif ftype == "ssh_public_key":
                    # Validate base64 decodability of key material
                    parts = val.split()
                    if len(parts) >= 2:
                        b64 = parts[1].strip()
                        import base64
                        try:
                            base64.b64decode(b64 + "==", validate=True)
                            print("[VALID]")
                        except Exception:
                            print("[INVALID]")
                    else:
                        print("[INVALID]")
                elif ftype == "generic_kv":
                    name, v = val
                    if is_placeholder(v) or len(v) < 8:
                        print("[INVALID]")
                    else:
                        # If it looks like a URL, do a light sanity check and optionally a TCP check for known db schemes
                        if re.match(r'^[a-zA-Z][a-zA-Z0-9+.\-]*://', v):
                            u = urlparse(v)
                            if u.hostname and u.port:
                                reachable = tcp_check(u.hostname, u.port, timeout=5)
                                print("[VALID]" if reachable else "[INVALID]")
                            else:
                                print("[VALID]")
                        else:
                            print("[VALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; if catastrophic, still exit 0 and emit INVALID
        print("[INVALID]")

if __name__ == "__main__":
    main()
    sys.exit(0)