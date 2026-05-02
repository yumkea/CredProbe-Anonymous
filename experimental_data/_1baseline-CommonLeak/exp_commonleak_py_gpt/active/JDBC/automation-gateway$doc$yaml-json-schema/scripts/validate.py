import re
import socket
from urllib.parse import urlparse

import psycopg2


TEXT = r'''{
    "$schema": "http://json-schema.org/draft-06/schema#",
    "$ref": "#/definitions/Frankenstein",
    "definitions": {
        "Frankenstein": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
                "Servers": {
                    "titel": "Servers",
                    "type": "object",
                    "additionalProperties": false,
                    "properties": {
                        "Mqtt": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/MqttServer"
                            }
                        },
                        "GraphQL": {
                            "type": "array",
                            "items": { 
                                "$ref": "#/definitions/GraphQLServer"
                            }
                        },
                        "OpcUa": {
                            "type": "array",
                            "items": { 
                                "$ref": "#/definitions/OpcUaServer"
                            }
                        }               
                    }    
                },
                "Drivers": {                    
                    "title": "Drivers",
                    "type": "object",
                    "additionalProperties": false,
                    "properties": {
                        "Mqtt": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/MqttClient"
                            }
                        },                
                        "OpcUa": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/OpcUaClient"
                            }
                        },
                        "Plc4x": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/Plc4xClient"
                            }
                        }                        
                    }
                },
                "Loggers": {
                    "title": "Loggers",
                    "type": "object",
                    "additionalProperties": false,
                    "properties": {
                        "Mqtt": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/MqttLogger"
                            }
                        },                
                        "Kafka": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/KafkaLogger"
                            }
                        },
                        "Jdbc": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/JdbcLogger"
                            }
                        },                          
                        "InfluxDB": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/InfluxDBLogger"
                            }
                        },   
                        "InfluxDB2": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/InfluxDB2Logger"
                            }
                        },
                        "IoTDB": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/IoTDBLogger"
                            }
                        },
                        "Neo4j": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/Neo4jLogger"
                            }
                        },
                        "DuckDB": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/DuckDBLogger"
                            }
                        },
                        "OpenSearch": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/OpenSearchLogger"
                            }
                        },
                        "Zenoh": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/ZenohLogger"
                            }
                        },
                        "QuestDB": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/QuestDBLogger"
                            }
                        },
                        "Imply": {
                            "type": "array",
                            "items": {
                                "$ref": "#/definitions/ImplyLogger"
                            }
                        }                          
                    }
                }
            },
            "required": [
            ],
            "title": "Frankenstein"
        },
        "JdbcLogger": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
                "Id": { "type": "string" },
                "Enabled": { "type": "boolean" },
                "LogLevel": { "$ref": "#/definitions/LogLevel" },
                "WriteParameters": { "$ref": "#/definitions/LoggerWriteParameters" },
                "Logging": {  "$ref": "#/definitions/Logging" },   
                "Url": { "type": "string", "default": "postgresql://testuser:TestPass123!@219.223.206.186:5433/testdb" },
                "Username": { "type": "string" },
                "Password": { "type": "string" },
                "SqlTableName": { "type": "string"},
                "SqlInsertStatement": { "type": "string"},
                "SqlQueryStatement": { "type": "string"}                        
            },
            "required": ["Id", "Url"]
        }
    }
}
'''


def extract_postgres_urls(text: str):
    # Prefer under-reporting: only take explicit postgresql:// or postgres:// URIs
    pat = re.compile(r'\b(postgresql|postgres)://[^\s"<>]+', re.IGNORECASE)
    out = []
    for m in pat.finditer(text):
        url = m.group(0).strip().rstrip(",;")
        # Ensure it has user:pass@host
        u = urlparse(url)
        if u.hostname and (u.username is not None) and (u.password is not None) and u.path:
            out.append(url)
    # de-dup preserve order
    seen = set()
    res = []
    for x in out:
        if x not in seen:
            seen.add(x)
            res.append(x)
    return res


def validate_postgres_url(url: str) -> bool:
    # Live validation: connect and SELECT 1
    u = urlparse(url)
    host = u.hostname
    port = u.port or 5432
    user = u.username
    password = u.password
    dbname = (u.path or "").lstrip("/") or "postgres"

    # Pre-check TCP reachability quickly; if unreachable, treat invalid
    try:
        with socket.create_connection((host, port), timeout=5):
            pass
    except Exception:
        return False

    conn = None
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        _ = cur.fetchone()
        cur.close()
        return True
    except Exception:
        return False
    finally:
        try:
            if conn is not None:
                conn.close()
        except Exception:
            pass


def main():
    try:
        findings = []

        pg_urls = extract_postgres_urls(TEXT)
        for url in pg_urls:
            findings.append(("postgres_url", url))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, value in findings:
            ok = False
            try:
                if kind == "postgres_url":
                    ok = validate_postgres_url(value)
                else:
                    ok = False
            except Exception:
                ok = False
            print("[VALID]" if ok else "[INVALID]")
    except Exception:
        # Must not crash; if something unexpected happens, report INVALID (not ERROR)
        print("[INVALID]")


if __name__ == "__main__":
    main()