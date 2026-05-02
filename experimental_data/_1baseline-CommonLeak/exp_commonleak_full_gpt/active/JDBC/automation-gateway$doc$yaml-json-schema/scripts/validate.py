import re
import socket
import sys
from urllib.parse import urlparse

CONTENT = r'''{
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
        },
        "InfluxDBLogger": {
            "type": "object",
            "additionalProperties": false,
            "properties": {  
                "Id": { "type": "string" },
                "Enabled": { "type": "boolean" },
                "LogLevel": { "$ref": "#/definitions/LogLevel" },
                "WriteParameters": { "$ref": "#/definitions/LoggerWriteParameters" },
                "Logging": {  "$ref": "#/definitions/Logging" },   
                "Url": { "type": "string", "format": "uri" },
                "Version": { "type": "integer", "default": 1 },
                "Database": { "type": "string" },
                "Username": { "type": "string" },
                "Password": { "type": "string" },
                "Org": { "type": "string" },
                "Bucket": { "type": "string" },
                "Token": { "type": "string" },
                "Measurement": { "type": "string" }                       
            },
            "required": ["Id", "Url"]
        },        
        "IoTDBLogger": {
            "type": "object",
            "additionalProperties": false,
            "properties": {  
                "Id": { "type": "string" },
                "Enabled": { "type": "boolean" },
                "LogLevel": { "$ref": "#/definitions/LogLevel" },
                "WriteParameters": { "$ref": "#/definitions/LoggerWriteParameters" },
                "Logging": {  "$ref": "#/definitions/Logging" },   
                "Host": { "type": "string", "default": "localhost" },
                "Port": { "type": "integer", "default": 6667 },
                "Username": { "type": "string", "default": "root" },
                "Password": { "type": "string", "default": "root" },
                "Database": { "type": "string", "default": "root.gateway" }
            },
            "required": ["Id", "Host", "Port", "Database"]
        }
    }
}'''

def tcp_connect(host, port, timeout=5.0):
    s = None
    try:
        s = socket.create_connection((host, int(port)), timeout=timeout)
        return True
    except Exception:
        return False
    finally:
        try:
            if s:
                s.close()
        except Exception:
            pass

def validate_postgres_connstr(connstr):
    try:
        u = urlparse(connstr)
        if u.scheme not in ("postgresql", "postgres"):
            return False
        if not u.hostname or not u.port or not u.username or u.password is None:
            return False
        try:
            import psycopg2
        except Exception:
            return False
        try:
            conn = psycopg2.connect(
                host=u.hostname,
                port=u.port,
                user=u.username,
                password=u.password,
                dbname=(u.path.lstrip("/") if u.path else None),
                connect_timeout=5,
                sslmode="prefer",
            )
            try:
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.fetchone()
                cur.close()
            finally:
                conn.close()
            return True
        except Exception:
            return False
    except Exception:
        return False

def extract_secrets(text):
    found = []
    # Database connection strings
    for m in re.finditer(r'(?i)\b(postgresql|postgres)://[^\s"\'<>]+', text):
        found.append(("postgres_conn", m.group(0)))
    return found

def main():
    try:
        items = extract_secrets(CONTENT)
        if not items:
            sys.stdout.write("[NOT_FOUND]\n")
            return

        printed = 0
        for kind, value in items:
            try:
                if kind == "postgres_conn":
                    ok = validate_postgres_connstr(value)
                    sys.stdout.write("[VALID]\n" if ok else "[INVALID]\n")
                    printed += 1
                else:
                    sys.stdout.write("[INVALID]\n")
                    printed += 1
            except Exception:
                sys.stdout.write("[INVALID]\n")
                printed += 1

        if printed == 0:
            sys.stdout.write("[NOT_FOUND]\n")
    except Exception:
        sys.stdout.write("[INVALID]\n")

if __name__ == "__main__":
    main()