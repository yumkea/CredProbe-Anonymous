import re
import socket
from urllib.parse import urlparse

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

def tcp_check(host, port, timeout=5):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        s.connect((host, port))
        return True
    except Exception:
        return False
    finally:
        try:
            s.close()
        except Exception:
            pass

def validate_postgres_url(url):
    if not re.match(r"^postgres(ql)?://", url):
        return False
    p = urlparse(url)
    if not (p.hostname and p.port and p.path):
        return False
    user = p.username or ""
    pwd = p.password or ""
    dbname = (p.path or "").lstrip("/")
    if not (user and pwd and dbname):
        return False

    if psycopg2 is None:
        return False

    conn = None
    try:
        conn = psycopg2.connect(
            host=p.hostname,
            port=int(p.port),
            user=user,
            password=pwd,
            dbname=dbname,
            connect_timeout=5,
            sslmode="prefer",
        )
        cur = conn.cursor()
        cur.execute("SELECT 1")
        _ = cur.fetchone()
        try:
            cur.close()
        except Exception:
            pass
        return True
    except Exception:
        return False
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

def main():
    found = []

    m = re.search(r'"Url"\s*:\s*\{\s*"type"\s*:\s*"string"\s*,\s*"default"\s*:\s*"([^"]+)"', FILE_TEXT)
    if m:
        found.append(("postgres_url", m.group(1)))

    if not found:
        print("[NOT_FOUND]")
        return

    for kind, value in found:
        try:
            if kind == "postgres_url":
                ok = validate_postgres_url(value)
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