import redis

def validate_redis_connection(url):
    try:
        client = redis.Redis.from_url(url, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        resp = client.ping()
        return resp is True
    except Exception:
        return False

def main():
    try:
        findings = [
            ("redis_conn", "redis://:TestPass123!@219.223.206.186:6380/0")
        ]

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "redis_conn":
                print("[VALID]" if validate_redis_connection(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()