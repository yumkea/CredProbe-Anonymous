import re
import socket
from urllib.parse import urlparse

def validate_postgres_url(url):
    try:
        p = urlparse(url)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        if not p.hostname or not p.username or p.password is None:
            return False
        if not p.path or p.path == "/":
            return False
        port = p.port or 5432
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        try:
            s.connect((p.hostname, port))
            return True
        except Exception:
            return False
        finally:
            s.close()
    except Exception:
        return False

def is_placeholder(v):
    if v is None:
        return True
    low = v.strip().lower()
    placeholders = {
        "xxx", "xxxx", "changeme", "todo", "example", "test",
        "your_key_here", "your_api_key_here", "<placeholder>", "placeholder"
    }
    return low in placeholders

def main():
    try:
        text = """apiVersion: apps/v1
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
        found = []

        db_urls = re.findall(r'(postgres(?:ql)?://[^\s"\']+)', text, flags=re.IGNORECASE)
        for u in db_urls:
            found.append(("postgres", u))

        outputs = []
        for typ, val in found:
            if typ == "postgres":
                if is_placeholder(val):
                    outputs.append("[INVALID]")
                else:
                    outputs.append("[VALID]" if validate_postgres_url(val) else "[INVALID]")

        if not outputs:
            print("[NOT_FOUND]")
        else:
            for o in outputs:
                print(o)
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()