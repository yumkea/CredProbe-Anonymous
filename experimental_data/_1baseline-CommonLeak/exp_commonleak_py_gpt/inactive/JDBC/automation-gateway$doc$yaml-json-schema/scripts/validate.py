import re
import sys
import socket
from urllib.parse import urlparse, unquote

try:
    import psycopg2
except Exception:
    psycopg2 = None


FILE_TEXT = r'''{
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
        "LogLevel": {
            "type": "string",
            "enum": ["INFO", "ALL", "SEVERE", "WARNING", "CONFIG", "FINE", "FINER", "FINEST", "OFF"]
        },        
        "MqttLogger": {
            "type": "object",
            "additionalProperties": false,
            "properties": {
                "Id": { "type": "string" },
                "Enabled": { "type": "boolean" },
                "LogLevel": { "$ref": "#/definitions/LogLevel" },
                "WriteParameters": { "$ref": "#/definitions/LoggerWriteParameters" },
                "Logging": {  "$ref": "#/definitions/Logging" },        
                "Host": { "type": "string", "default": "localhost" },
                "Port": { "type": "integer", "default": 1883 },
                "Ssl": { "type": "boolean", "default": false },     
                "TrustAll": { "type": "boolean" },     
                "Username": { "type": "string" },
                "Password": { "type": "string" },                                      
                "ClientId": { "type": "string" },                                      
                "CleanSession": { "type": "boolean" },
                "Qos": { "type": "integer" },
                "Retained": { "type": "boolean" },
                "Topic": { "type": "string" },
                "Format": { "type": "string", "enum": ["Raw", "Json", "JsonSimple", "SparkplugB"]},
                "BulkMessages": { "type": "boolean" },
                "MaxMessageSizeKb": { "type": "integer" }                        
            },
            "required": ["Id", "Host"]               
        },              
        "KafkaLogger": {
            "type": "object",
            "additionalProperties": false,
            "properties": {  
                "Id": { "type": "string" },
                "Enabled": { "type": "boolean" },
                "LogLevel": { "$ref": "#/definitions/LogLevel" },
                "WriteParameters": { "$ref": "#/definitions/LoggerWriteParameters" },
                "Logging": {  "$ref": "#/definitions/Logging" },                        
                "Servers": { "type": "string", "default": "localhost:9092" },
                "TopicName": { "type": "string" },   
                "KeyName": { "type": "string" },
                "Format": { "type": "string", "enum": ["Raw", "Json", "JsonSimple", "SparkplugB"]},
                "Configs": { "$ref": "#/definitions/KafkaPublisherConfigs" }                                                      
            },
            "required": ["Id", "Servers"]               
        },
        "ZenohLogger": {
            "type": "object",
            "additionalProperties": false,
            "properties": {  
                "Id": { "type": "string" },
                "Enabled": { "type": "boolean" },
                "LogLevel": { "$ref": "#/definitions/LogLevel" },
                "WriteParameters": { "$ref": "#/definitions/LoggerWriteParameters" },
                "Logging": {  "$ref": "#/definitions/Logging" },   
                "Format": { "type": "string", "enum": ["Raw", "Json", "JsonSimple", "SparkplugB"]},
                "Key": { "type": "string", "default": "gateway" }
            },
            "required": ["Id"]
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
                "Url": { "type": "string", "default": "postgresql://testuser11:TestPass123!@219.223.206.186:5433/testdb" },
                "Username": { "type": "string" },
                "Password": { "type": "string" },
                "SqlTableName": { "type": "string"},
                "SqlInsertStatement": { "type": "string"},
                "SqlQueryStatement": { "type": "string"}                        
            },
            "required": ["Id", "Url"]
        }
    }
}'''


def safe_print(label):
    sys.stdout.write(label + "\n")


def tcp_check(host, port, timeout=5.0):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False


def validate_postgres_uri(uri):
    try:
        p = urlparse(uri)
        if p.scheme not in ("postgresql", "postgres"):
            return False
        host = p.hostname
        port = p.port or 5432
        dbname = (p.path or "").lstrip("/") or None
        user = unquote(p.username) if p.username else None
        password = unquote(p.password) if p.password else None
        if not host or not user or password is None:
            return False

        if psycopg2 is None:
            return False

        conn = psycopg2.connect(
            host=host,
            port=port,
            dbname=dbname,
            user=user,
            password=password,
            connect_timeout=5,
            sslmode="prefer",
        )
        try:
            conn.set_session(readonly=True, autocommit=True)
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            row = cur.fetchone()
            return row is not None and row[0] == 1
        finally:
            try:
                conn.close()
            except Exception:
                pass
    except Exception:
        return False


def main():
    try:
        findings = []

        # PostgreSQL connection string in schema default
        pg_uri_match = re.search(r'"default"\s*:\s*"(postgres(?:ql)?://[^"]+)"', FILE_TEXT)
        if pg_uri_match:
            pg_uri = pg_uri_match.group(1)
            findings.append(("postgres_uri", pg_uri))

        if not findings:
            safe_print("[NOT_FOUND]")
            return

        for kind, value in findings:
            try:
                if kind == "postgres_uri":
                    ok = validate_postgres_uri(value)
                    safe_print("[VALID]" if ok else "[INVALID]")
                else:
                    safe_print("[INVALID]")
            except Exception:
                safe_print("[INVALID]")
    except Exception:
        # Must not crash
        safe_print("[INVALID]")


if __name__ == "__main__":
    main()