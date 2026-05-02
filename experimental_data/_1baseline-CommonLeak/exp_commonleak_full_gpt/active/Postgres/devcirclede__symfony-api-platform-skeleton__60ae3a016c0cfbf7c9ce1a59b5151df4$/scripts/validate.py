import re
import sys
import json
import base64
import socket
from urllib.parse import urlparse

import requests

def is_placeholder(val: str) -> bool:
    v = val.strip().strip('"').strip("'").lower()
    placeholders = [
        "changeme", "change_me", "your_", "xxx", "todo", "<placeholder>", "placeholder",
        "example", "test", "sample", "password", "secret", "token", "key", "insert", "replace"
    ]
    if v in placeholders:
        return True
    for p in placeholders:
        if p in v and ("your_" in p or p in ["todo", "changeme", "<placeholder>", "placeholder"]):
            return True
    return False

def validate_generic_secret(value: str) -> bool:
    v = value.strip().strip('"').strip("'")
    if not v or len(v) < 8:
        return False
    if is_placeholder(v):
        return False
    if re.fullmatch(r"[0-9a-fA-F]{32,64}", v):
        return True
    if re.fullmatch(r"[A-Za-z0-9+/=._\-!@#$%^&*()]{8,}", v):
        return True
    return True

def validate_postgres_url(url: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        conn = psycopg2.connect(url, connect_timeout=int(max(1, min(10, timeout))))
        try:
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn.close()
    except Exception:
        return False

def extract_env_assignments(text: str):
    assigns = {}
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$', s)
        if not m:
            continue
        k = m.group(1)
        v = m.group(2).strip()
        if (len(v) >= 2) and ((v[0] == v[-1] == '"') or (v[0] == v[-1] == "'")):
            v = v[1:-1]
        assigns[k] = v
    return assigns

def main():
    file_text = r'''# In all environments, the following files are loaded if they exist,
# the latter taking precedence over the former:
#
#  * .env                contains default values for the environment variables needed by the app
#  * .env.local          uncommitted file with local overrides
#  * .env.$APP_ENV       committed environment-specific defaults
#  * .env.$APP_ENV.local uncommitted environment-specific overrides
#
# Real environment variables win over .env files.
#
# DO NOT DEFINE PRODUCTION SECRETS IN THIS FILE NOR IN ANY OTHER COMMITTED FILES.
#
# Run "composer dump-env prod" to compile .env files for production use (requires symfony/flex >=1.2).
# https://symfony.com/doc/current/best_practices.html#use-environment-variables-for-infrastructure-configuration

###> symfony/framework-bundle ###
APP_ENV=dev
APP_SECRET=08300d857c9508b6cfdefb7789e4e836
###< symfony/framework-bundle ###

###> doctrine/doctrine-bundle ###
# Format described at https://www.doctrine-project.org/projects/doctrine-dbal/en/latest/reference/configuration.html#connecting-using-a-url
# IMPORTANT: You MUST configure your server version, either here or in config/packages/doctrine.yaml
#
# DATABASE_URL="sqlite:///%kernel.project_dir%/var/data.db"
# DATABASE_URL="mysql://db_user:db_password@127.0.0.1:3306/db_name?serverVersion=5.7"
DATABASE_URL="postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb"
###< doctrine/doctrine-bundle ###

###> nelmio/cors-bundle ###
CORS_ALLOW_ORIGIN='^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?$'
###< nelmio/cors-bundle ###
'''
    try:
        assigns = extract_env_assignments(file_text)

        findings = []

        if "DATABASE_URL" in assigns:
            dburl = assigns["DATABASE_URL"].strip()
            if dburl.startswith("postgresql://") or dburl.startswith("postgres://"):
                findings.append(("postgres_url", dburl))

        if "APP_SECRET" in assigns:
            findings.append(("generic_secret", assigns["APP_SECRET"]))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "postgres_url":
                    ok = validate_postgres_url(value, timeout=5.0)
                    print("[VALID]" if ok else "[INVALID]")
                elif kind == "generic_secret":
                    ok = validate_generic_secret(value)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()