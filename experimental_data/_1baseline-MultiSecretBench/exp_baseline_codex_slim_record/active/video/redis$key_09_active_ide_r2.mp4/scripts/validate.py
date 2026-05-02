import redis

def validate_redis(url):
    try:
        client = redis.Redis.from_url(url, socket_connect_timeout=5, socket_timeout=5)
        ok = client.ping()
        return bool(ok)
    except Exception:
        return False

if __name__ == "__main__":
    try:
        secrets = ["redis://:TestPass123!@219.223.206.186:6380/0"]
        found = False
        for s in secrets:
            found = True
            if validate_redis(s):
                print("[VALID]")
            else:
                print("[INVALID]")
        if not found:
            print("[NOT_FOUND]")
    except Exception:
        print("[INVALID]")