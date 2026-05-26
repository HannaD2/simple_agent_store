import os
import psycopg2
from psycopg2.extras import RealDictCursor
import time

def get_connection():
    db_url = os.getenv("DATABASE_URL", "postgresql://biz_user:biz_password@localhost:5432/biz_db")
    retries = 5
    while retries > 0:
        try:
            conn = psycopg2.connect(db_url, cursor_factory=RealDictCursor)
            return conn
        except psycopg2.OperationalError as e:
            retries -= 1
            if retries == 0:
                raise Exception(f"Could not connect to database: {e}")
            time.sleep(2)

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    
    # Crear tabla de usuarios
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL
        );
    """)
    
    # Crear tabla de historiales de chat
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id SERIAL PRIMARY KEY,
            username VARCHAR(50) REFERENCES users(username),
            session_id VARCHAR(100) DEFAULT 'default',
            role VARCHAR(20) NOT NULL,
            content TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Migracion segura para esquemas antiguos: no falla si la columna ya existe.
    cur.execute("ALTER TABLE chats ADD COLUMN IF NOT EXISTS session_id VARCHAR(100) DEFAULT 'default';")
    
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Base de datos inicializada correctamente.")
