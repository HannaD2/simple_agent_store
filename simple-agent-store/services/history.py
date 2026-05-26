from services.db import get_connection

def cargar_historial(user_id: str, session_id: str = "default") -> list[dict]:
    """Carga el historial guardado de un usuario y una sesión desde PostgreSQL."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT role, content FROM chats WHERE username = %s AND session_id = %s ORDER BY timestamp ASC", (user_id, session_id))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [{"role": r["role"], "content": r["content"]} for r in rows]
    except Exception as e:
        print(f"Error al cargar historial: {e}")
        return []

def guardar_turno(user_id: str, session_id: str, pregunta: str, respuesta: str) -> None:
    """Añade un par pregunta/respuesta al historial en PostgreSQL."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        cur.execute("INSERT INTO chats (username, session_id, role, content) VALUES (%s, %s, %s, %s)", (user_id, session_id, "user", pregunta))
        cur.execute("INSERT INTO chats (username, session_id, role, content) VALUES (%s, %s, %s, %s)", (user_id, session_id, "assistant", respuesta))
        
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error al guardar el turno en la BD: {e}")

def historial_a_gradio(user_id: str, session_id: str = "default") -> list[dict]:
    """
    Convierte el historial guardado al formato que espera Gradio 6 Chatbot.
    """
    return cargar_historial(user_id, session_id)

def obtener_sesiones(user_id: str) -> list[tuple[str, str]]:
    """
    Devuelve las sesiones de un usuario.
    Retorna una lista de tuplas (session_id, titulo_resumen).
    """
    try:
        conn = get_connection()
        cur = conn.cursor()
        # Obtenemos los session_ids únicos y el primer mensaje de usuario como título
        cur.execute("""
            SELECT session_id, min(timestamp) as start_time 
            FROM chats 
            WHERE username = %s 
            GROUP BY session_id 
            ORDER BY start_time DESC
        """, (user_id,))
        sessions = cur.fetchall()
        
        resultados = []
        for s in sessions:
            s_id = s['session_id']
            # Buscar el primer mensaje para usarlo de título
            cur.execute("SELECT content FROM chats WHERE username = %s AND session_id = %s AND role = 'user' ORDER BY timestamp ASC LIMIT 1", (user_id, s_id))
            row = cur.fetchone()
            titulo = row['content'][:30] + "..." if row and row['content'] else "Nueva Conversación"
            resultados.append((s_id, titulo))
            
        cur.close()
        conn.close()
        return resultados
    except Exception as e:
        print(f"Error al obtener sesiones: {e}")
        return []
