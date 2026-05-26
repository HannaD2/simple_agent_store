import bcrypt
from services.db import get_connection, init_db

# Inicializamos la base de datos al arrancar
try:
    init_db()
except Exception as e:
    print(f"Advertencia: No se pudo conectar a PostgreSQL. Asegúrate de que el contenedor esté corriendo. Error: {e}")

def register_user(username, password):
    if not username or not password:
        return False, "⚠️ Usuario o contraseña inválidos."
        
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Verificar si existe
        cur.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cur.fetchone():
            cur.close()
            conn.close()
            return False, "⚠️ El usuario ya existe. Intenta iniciar sesión."
            
        # Hashear la contraseña por seguridad
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Insertar en DB
        cur.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)", (username, hashed_pw))
        conn.commit()
        
        cur.close()
        conn.close()
        return True, "✅ Usuario registrado exitosamente. Ahora puedes ingresar."
    except Exception as e:
        return False, f"Error al registrar usuario: {e}"

def verify_user(username, password):
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("SELECT password_hash FROM users WHERE username = %s", (username,))
        row = cur.fetchone()
        
        cur.close()
        conn.close()
        
        if row:
            stored_hash = row['password_hash'].encode('utf-8')
            # Comparar la contraseña en texto plano con el hash de la base de datos
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
                return True
                
        return False
    except Exception:
        return False
