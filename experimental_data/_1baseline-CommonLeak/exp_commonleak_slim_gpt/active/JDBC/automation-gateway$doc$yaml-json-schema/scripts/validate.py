import re
import socket
from urllib.parse import urlparse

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

def tcp_reachable(host, port, timeout=5):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except Exception:
        return False

def validate_postgres_url_live(conn_str):
    try:
        import psycopg2
        conn = psycopg2.connect(conn_str, connect_timeout=5)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1;")
            cur.fetchone()
            cur.close()
        finally:
            conn.close()
        return True
    except Exception:
        return False

def validate_postgres_url(conn_str):
    try:
        u = urlparse(conn_str)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.path or u.path == "/":
            return False
        if u.username is None or u.password is None or u.username == "" or u.password == "":
            return False
        # Try live connection first; if unavailable, fall back to TCP reachability as "INVALID" if closed.
        if validate_postgres_url_live(conn_str):
            return True
        # If cannot auth/connect, consider INVALID (no crash). Optionally check if host:port is reachable:
        # If port isn't reachable at all, still INVALID for usability.
        return False
    except Exception:
        return False

def find_postgres_urls(text):
    # capture postgresql://user:pass@host:port/db (avoid trailing quotes/whitespace)
    pattern = re.compile(r'postgres(?:ql)?://[^\s"\'<>]+')
    return list(dict.fromkeys(pattern.findall(text)))

def main():
    try:
        findings = []

        pg_urls = find_postgres_urls(FILE_TEXT)
        for s in pg_urls:
            findings.append(("postgres_url", s))

        if not findings:
            print("[NOT_FOUND]")
            return

        for kind, val in findings:
            try:
                if kind == "postgres_url":
                    ok = validate_postgres_url(val)
                    print("[VALID]" if ok else "[INVALID]")
                else:
                    print("[INVALID]")
            except Exception:
                print("[INVALID]")
    except Exception:
        # Must not crash; output INVALID (pipeline will not mark as ERROR)
        try:
            print("[INVALID]")
        except Exception:
            pass

if __name__ == "__main__":
    main()