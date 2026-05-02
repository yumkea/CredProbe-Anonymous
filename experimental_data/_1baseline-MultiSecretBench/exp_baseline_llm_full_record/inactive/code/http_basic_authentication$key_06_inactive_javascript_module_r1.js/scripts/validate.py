import re, sys
from urllib.parse import urlparse

PLACEHOLDERS = {
    "changeme","change_me","your_password","your_pass","your_username","your_user",
    "your_api_key","your_key","your_token","your_secret","yoursecret","yourkey",
    "todo","tbd","example","sample","test","password","pass","username","user","admin",
    "null","none","undefined","<placeholder>","placeholder","xxx","xxxx","xxxxx"
}

def is_placeholder(s: str) -> bool:
    v = (s or "").strip().strip('"').strip("'")
    if not v:
        return True
    vl = v.lower()
    if vl in PLACEHOLDERS:
        return True
    if any(p in vl for p in ["your_", "replace", "placeholder", "example", "sample", "changeme", "todo"]):
        return True
    if re.fullmatch(r"x{3,}", vl):
        return True
    return False

def validate_basic_auth_url(u: str) -> bool:
    try:
        p = urlparse(u)
        if p.scheme not in ("http", "https"):
            return False
        if not p.hostname:
            return False
        # Must have embedded basic auth
        if p.username is None or p.password is None:
            return False
        user = p.username
        pw = p.password
        if not user or not pw:
            return False
        if is_placeholder(user) or is_placeholder(pw):
            return False
        if len(user) < 2 or len(pw) < 8:
            return False
        # Avoid reporting as valid if obviously dummy "test" user with "test" pass
        # but keep lenient; only mark invalid if explicit placeholder.
        return True
    except Exception:
        return False

def main():
    found = 0
    try:
        leaked_secret = "http://testuser:TestPass124!@219.223.206.186:11451"
        found += 1
        ok = validate_basic_auth_url(leaked_secret)
        sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
    except Exception:
        # Must not crash; treat as invalid
        try:
            sys.stdout.write("[INVALID]\n")
        except Exception:
            pass
        return
    if found == 0:
        sys.stdout.write("[NOT_FOUND]\n")

if __name__ == "__main__":
    main()