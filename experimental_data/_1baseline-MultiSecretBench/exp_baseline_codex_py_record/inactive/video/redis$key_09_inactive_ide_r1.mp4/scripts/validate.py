import redis

def validate_redis_connection_string(conn_str: str) -> bool:
    try:
        client = redis.Redis.from_url(conn_str, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        client.ping()
        return True
    except Exception:
        return False

def main():
    try:
        findings = [
            ("redis_conn", "redis://:TestPass124!@219.223.206.186:6380/0"),
        ]

        if not findings:
            print("[NOT_FOUND]")
            return

        for ftype, value in findings:
            if ftype == "redis_conn":
                print("[VALID]" if validate_redis_connection_string(value) else "[INVALID]")
            else:
                print("[INVALID]")
    except Exception:
        print("[INVALID]")

if __name__ == "__main__":
    main()