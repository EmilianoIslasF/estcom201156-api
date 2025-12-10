import pymysql

HOST = "estcom-db.c1akaec0nf7.us-east-2.rds.amazonaws.com"
USER = "admin"
PASSWORD = "Emiliano1234"
DB = "mysql"   # Nos conectamos al sistema primero

def init_db():
    conn = pymysql.connect(
        host=HOST,
        user=USER,
        password=PASSWORD,
        database=DB,
        autocommit=True
    )
    cur = conn.cursor()
    
    # Crear base si no existe
    cur.execute("CREATE DATABASE IF NOT EXISTS estcom_db;")
    cur.execute("USE estcom_db;")
    
    # Crear tabla logs
    cur.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cylinders INT,
            displacement FLOAT,
            horsepower FLOAT,
            weight FLOAT,
            acceleration FLOAT,
            prediction FLOAT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    
    cur.close()
    conn.close()
