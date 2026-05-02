import redis

def validate_redis_connection(url: str) -> bool:
    try:
        client = redis.Redis.from_url(url, socket_connect_timeout=5, socket_timeout=5, decode_responses=True)
        return bool(client.ping())
    except Exception:
        return False

if __name__ == "__main__":
    try:
        findings = ["redis://:TestPass124!@219.223.206.186:6380/0"]
        if not findings:
            print("[NOT_FOUND]")
        else:
            for item in findings:
                if validate_redis_connection(item):
                    print("[VALID]")
                else:
                    print("[INVALID]")
    except Exception:
        print("[INVALID]")