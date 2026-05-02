import re
import socket
from urllib.parse import urlparse

def safe_print(label):
    if label in ("[VALID]", "[INVALID]", "[NOT_FOUND]"):
        print(label)

PLACEHOLDER_RE = re.compile(
    r"^(?:x+|todo|tbd|changeme|change_me|your[_-]?(?:api[_-]?key|key|token|secret|password)[_-]?here|example|test|dummy|null|none|nil|password|secret|token|apikey)$",
    re.IGNORECASE,
)

def is_placeholder(s: str) -> bool:
    s2 = (s or "").strip().strip("\"'").strip()
    if not s2:
        return True
    return bool(PLACEHOLDER_RE.match(s2))

def validate_generic_secret(val: str) -> bool:
    if val is None:
        return False
    v = val.strip()
    if is_placeholder(v):
        return False
    return len(v) >= 8

def validate_pg_conn(conn: str, timeout: float = 5.0) -> bool:
    try:
        import psycopg2
    except Exception:
        return False
    try:
        # Prefer direct params with connect_timeout
        u = urlparse(conn)
        if u.scheme not in ("postgres", "postgresql"):
            return False
        user = u.username or ""
        password = u.password or ""
        host = u.hostname or ""
        port = u.port or 5432
        dbname = (u.path or "").lstrip("/") or ""
        if not host or not user or not dbname:
            return False
        connobj = psycopg2.connect(
            user=user,
            password=password,
            host=host,
            port=port,
            dbname=dbname,
            connect_timeout=int(max(1, round(timeout))),
        )
        try:
            connobj.autocommit = True
            cur = connobj.cursor()
            try:
                cur.execute("SELECT 1")
                row = cur.fetchone()
                return row is not None and row[0] == 1
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
        finally:
            try:
                connobj.close()
            except Exception:
                pass
    except Exception:
        return False

def validate_mongo_seed(seed: str, timeout: float = 5.0) -> bool:
    # No credentials present; do a TCP reachability check only
    try:
        if not seed:
            return False
        host, port = seed, 27017
        if ":" in seed:
            h, p = seed.rsplit(":", 1)
            host = h.strip()
            try:
                port = int(p.strip())
            except Exception:
                return False
        if not host:
            return False
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def extract_artifacts(text: str):
    artifacts = []

    # application.secret
    m = re.search(r"(?m)^\s*application\.secret\s*=\s*(\S+)\s*$", text)
    if m:
        artifacts.append(("generic_secret", m.group(1)))

    # PostgreSQL connection string (commented but still present)
    for m in re.finditer(r"(postgres(?:ql)?://[^\s'\"#]+)", text):
        artifacts.append(("postgres_conn", m.group(1)))

    # Mongo seeds
    m = re.search(r"(?m)^\s*morphia\.db\.seeds\s*=\s*([^\s#]+)\s*$", text)
    if m:
        artifacts.append(("mongo_seed", m.group(1)))

    return artifacts

def main():
    content = r"""# This is the main configuration file for the application.
# ~~~~~
application.name=aida

# Application mode
# ~~~~~
# Set to dev to enable instant reloading and other development help.
# Otherwise set to prod.
application.mode=dev
%prod.application.mode=prod

# Secret key
# ~~~~~
# The secret key is used to secure cryptographics functions
# If you deploy your application to several instances be sure to use the same key !
application.secret=dCGrDCy3BVAUPyBfI067XRLdVYxk42MeXY2TToo8vEbe0GV2SQvSzKGWOOo4JHdL

# i18n
# ~~~~~
# Define locales used by your application.
# You can then place localized messages in conf/messages.{locale} files
# application.langs=fr,en,ja

# Date format
# ~~~~~
date.format=yyyy-MM-dd
# date.format.fr=dd/MM/yyyy

# Server configuration
# ~~~~~
# If you need to change the HTTP port, uncomment this (default is set to 9000)
# http.port=9000
#
# By default the server listen for HTTP on the wilcard address.
# You can restrict this.
# http.address=127.0.0.1
#
# Use this if you don't host your Play application at the root of the domain
# you're serving it from. This parameter has no effect when deployed as a
# war, because the path will be handled by the application server.
# http.path=/

# Session configuration
# ~~~~~~~~~~~~~~~~~~~~~~
# By default, session will be written to the transient PLAY_SESSION cookie.
# The cookies are not secured by default, only set it to true
# if you're serving your pages through https.
# application.session.cookie=PLAY
# application.session.maxAge=1h
# application.session.secure=false

# Session/Cookie sharing between subdomain
# ~~~~~~~~~~~~~~~~~~~~~~
# By default a cookie is only valid for a specific domain. By setting
# application.defaultCookieDomain to '.example.com', the cookies
# will be valid for all domains ending with '.example.com', ie:
# foo.example.com and bar.example.com
# application.defaultCookieDomain=.example.com

# JVM configuration
# ~~~~~
# Define which port is used by JPDA when application is in debug mode (default is set to 8000)
# jpda.port=8000
#
# Java source level => 1.5, 1.6 or 1.7 (experimental)
# java.source=1.5

# Log level
# ~~~~~
# Specify log level for your application.
# If you want a very customized log, create a log4j.properties file in the conf directory
# application.log=INFO
#
# More logging configuration
# application.log.path=/log4j.properties
# application.log.system.out=off

# Database configuration
# ~~~~~ 
# Enable a database engine if needed.
#
# To quickly set up a development database, use either:
#   - mem : for a transient in memory database (H2 in memory)
#   - fs  : for a simple file written database (H2 file stored)
# db=mem
#
# To connect to a local MySQL5 database, use:
# db=mysql://user:pwd@host/database
#
# To connect to a local PostgreSQL9 database, use:
# db=postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb
#
# If you need a full JDBC configuration use the following :
# db.url=jdbc:postgresql:database_name
# db.driver=org.postgresql.Driver
# db.user=root
# db.pass=secret
#
# Connections pool configuration :
# db.pool.timeout=1000
# db.pool.maxSize=30tgr
# db.pool.minSize=10
#
# If you want to reuse an existing Datasource from your application server, use:
# db=java:/comp/env/jdbc/myDatasource
#
# When using an existing Datasource, it's sometimes needed to destroy it when
# the application is stopped. Depending on the datasource, you can define a
# generic "destroy" method :
# db.destroyMethod=close

# JPA Configuration (Hibernate)
# ~~~~~
#
# Specify the custom JPA dialect to use here (default to guess):
# jpa.dialect=org.hibernate.dialect.PostgreSQLDialect
#
# Specify the ddl generation pattern to use. Set to none to disable it 
# (default to update in DEV mode, and none in PROD mode):
# jpa.ddl=update
#
# Debug SQL statements (logged using DEBUG level):
# jpa.debugSQL=true
#
# You can even specify additional hibernate properties here:
# hibernate.use_sql_comments=true
# ...
#
# Store path for Blob content
attachments.path=data/attachments

# Memcached configuration
# ~~~~~ 
# Enable memcached if needed. Otherwise a local cache is used.
# memcached=enabled
#
# Specify memcached host (default to 127.0.0.1:11211)
# memcached.host=127.0.0.1:11211
#
# Or you can specify multiple host to build a distributed cache
# memcached.1.host=127.0.0.1:11211
# memcached.2.host=127.0.0.1:11212
#
# Use plain SASL to authenticate for memcached
# memcached.user=
# memcached.password=

# HTTP Response headers control for static files
# ~~~~~
# Set the default max-age, telling the user's browser how long it should cache the page.
# Default is 3600 (one hour). Set it to 0 to send no-cache.
# This is only read in prod mode, in dev mode the cache is disabled.
# http.cacheControl=3600

# If enabled, Play will generate entity tags automatically and send a 304 when needed.
# Default is true, set it to false to deactivate use of entity tags.
# http.useETag=true

# Custom mime types
# mimetype.xpi=application/x-xpinstall

# WS configuration
# ~~~~~
# Default engine is Async Http Client, uncomment to use
# the JDK's internal implementation
# webservice = urlfetch
# If you need to set proxy params for WS requests
# http.proxyHost = localhost
# http.proxyPort = 3128
# http.proxyUser = jojo
# http.proxyPassword = jojo

# Mail configuration
# ~~~~~ 
# Default is to use a mock Mailer
mail.smtp=mock

# Or, specify mail host configuration
# mail.smtp.host=127.0.0.1
# mail.smtp.user=admin
# mail.smtp.pass=
# mail.smtp.channel=ssl

# Url-resolving in Jobs
# ~~~~~~
# When rendering templates with reverse-url-resoling (@@{..}) in Jobs (which do not have an inbound Http.Request),
# ie if sending a HtmlMail, Play need to know which url your users use when accessing your app.
# %test.application.baseUrl=http://localhost:9000/
# %prod.application.baseUrl=http://www.yourdomain.com/

# Jobs executor
# ~~~~~~
# Size of the Jobs pool
# play.jobs.pool=10

# Execution pool
# ~~~~~
# Default to 1 thread in DEV mode or (nb processors + 1) threads in PROD mode.
# Try to keep a low as possible. 1 thread will serialize all requests (very useful for debugging purpose)
# play.pool=3

# Open file from errors pages
# ~~~~~
# If your text editor supports opening files by URL, Play! will
# dynamically link error pages to files 
#
# Example, for textmate:
# play.editor=txmt://open?url=file://%s&line=%s

# Testing. Set up a custom configuration for test mode
# ~~~~~
#%test.module.cobertura=${play.path}/modules/cobertura
%test.application.mode=dev
%test.db.url=jdbc:h2:mem:play;MODE=MYSQL;LOCK_MODE=0
%test.jpa.ddl=create
%test.mail.smtp=mock

#mongodb
morphia.db.seeds=127.0.0.1:27017
morphia.db.name=aida

#morphia.db.name=aida
"""
    artifacts = extract_artifacts(content)
    if not artifacts:
        safe_print("[NOT_FOUND]")
        return

    for kind, value in artifacts:
        try:
            if kind == "generic_secret":
                safe_print("[VALID]" if validate_generic_secret(value) else "[INVALID]")
            elif kind == "postgres_conn":
                safe_print("[VALID]" if validate_pg_conn(value, timeout=5.0) else "[INVALID]")
            elif kind == "mongo_seed":
                safe_print("[VALID]" if validate_mongo_seed(value, timeout=5.0) else "[INVALID]")
            else:
                safe_print("[INVALID]")
        except Exception:
            safe_print("[INVALID]")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        # Must exit 0 and must not print [ERROR]
        safe_print("[INVALID]")