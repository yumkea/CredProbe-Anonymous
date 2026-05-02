import re
import base64
import json
import socket
from urllib.parse import urlparse, unquote

def is_placeholder(val: str) -> bool:
    v = (val or "").strip().strip("'").strip('"').lower()
    if not v:
        return True
    placeholders = [
        "changeme", "change_me", "your_key_here", "yourapikeyhere", "your_api_key_here",
        "todo", "tbd", "xxx", "xxxx", "<placeholder>", "placeholder", "example", "test"
    ]
    return any(p in v for p in placeholders)

def validate_generic_secret(val: str) -> bool:
    if val is None:
        return False
    v = val.strip().strip("'").strip('"')
    if is_placeholder(v):
        return False
    return len(v) >= 8

def validate_pg_url(conn: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
        from psycopg2 import OperationalError
    except Exception:
        return False

    try:
        u = urlparse(conn.strip().strip('"').strip("'"))
        if u.scheme not in ("postgresql", "postgres"):
            return False
        host = u.hostname
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or None
        user = unquote(u.username) if u.username is not None else None
        password = unquote(u.password) if u.password is not None else None
        if not host or not user or password is None or not dbname:
            return False

        conn_obj = psycopg2.connect(
            host=host, port=port, dbname=dbname, user=user, password=password,
            connect_timeout=int(max(1, timeout))
        )
        try:
            cur = conn_obj.cursor()
            cur.execute("SELECT 1")
            cur.fetchone()
            cur.close()
            return True
        finally:
            conn_obj.close()
    except Exception:
        return False

def detect_items(text: str):
    items = []

    # Symfony APP_SECRET / generic secrets
    m = re.search(r'(?m)^\s*APP_SECRET\s*=\s*([^\r\n#]+)\s*$', text)
    if m:
        val = m.group(1).strip()
        items.append(("generic_secret", val))

    # DATABASE_URL (postgres)
    m = re.search(r'(?m)^\s*DATABASE_URL\s*=\s*(".*?"|\'.*?\'|[^\r\n#]+)\s*$', text)
    if m:
        val = m.group(1).strip()
        items.append(("postgres_url", val.strip('"').strip("'")))

    return items

def main():
    file_text = r"""# In all environments, the following files are loaded if they exist,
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
DATABASE_URL="postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb"
###< doctrine/doctrine-bundle ###

###> nelmio/cors-bundle ###
CORS_ALLOW_ORIGIN='^https?://(localhost|127\.0\.0\.1)(:[0-9]+)?$'
###< nelmio/cors-bundle ###
"""
    items = detect_items(file_text)
    if not items:
        print("[NOT_FOUND]")
        return

    for kind, val in items:
        try:
            if kind == "postgres_url":
                ok = validate_pg_url(val, timeout=5.0)
                print("[VALID]" if ok else "[INVALID]")
            elif kind == "generic_secret":
                ok = validate_generic_secret(val)
                print("[VALID]" if ok else "[INVALID]")
            else:
                print("[INVALID]")
        except Exception:
            print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("[INVALID]")