# BizManager AI

Agente de negocios conversacional construido con **LangGraph** y **OpenAI**, con interfaz web (FastAPI + Jinja2). Permite gestionar inventario, finanzas y agenda mediante lenguaje natural.

## Características

- **Agente ReAct** con memoria de sesión por usuario (LangGraph + MemorySaver)
- **Autenticación** de usuarios con contraseñas hasheadas (bcrypt) y sesiones firmadas
- **Persistencia** de historial de chat en PostgreSQL
- **Interfaz web** en `http://localhost:7860` (FastAPI)
- **Herramientas del agente:**
  - `gestionar_inventario` — consulta productos con stock bajo
  - `calcular_valor_inventario` — calcula el valor total del stock
  - `analizar_finanzas` — estima beneficio neto (30%) sobre un monto
  - `guardar_agenda` — registra eventos en `data/agenda.txt`

---

## Requisitos previos

- Python 3.11+
- Docker y Docker Compose

---

## Instalación y configuración

### 1. Clonar el repositorio

```bash
git clone <https://github.com/HannaD2/simple_agent_store.git>
cd simple-agetn-store
```

### 2. Crear el entorno virtual

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
pip install psycopg2-binary bcrypt
```

### 4. Crear el archivo `.env`

Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
# Obligatorio: clave de API de OpenAI
OPENAI_API_KEY=sk-...

# Obligatorio: cadena secreta para firmar las cookies de sesión
SECRET_KEY=cambia-esto-por-un-valor-seguro

# Opcional: URL de conexión a PostgreSQL (usa el valor por defecto si corres con Docker Compose)
DATABASE_URL=postgresql://biz_user:biz_password@localhost:5432/biz_db
```

| Variable | Descripción | Requerida |
|---|---|---|
| `OPENAI_API_KEY` | Clave de API de OpenAI | Sí |
| `SECRET_KEY` | Secreto para las sesiones HTTP (debe ser una cadena larga y aleatoria) | Sí |
| `DATABASE_URL` | URL de conexión a PostgreSQL | No (tiene valor por defecto) |

### 5. Levantar la base de datos

```bash
docker compose up -d db
```

Esto inicia un contenedor PostgreSQL en el puerto `5432`. Las tablas se crean automáticamente al arrancar la aplicación.

---

## Ejecución

### Interfaz web

```bash
python run_ui.py
```

Accede en `http://localhost:7860`. Regístrate con un usuario nuevo o inicia sesión si ya tienes cuenta.

---

## Ejecución con Docker Compose (todo en un comando)

Asegúrate de tener el `.env` creado y luego:

```bash
docker compose up --build
```

Esto levanta la base de datos y la aplicación juntas. La app estará disponible en `http://localhost:7860`.

---

## Estructura del proyecto

```
.
├── core/
│   ├── agent.py          # Inicialización del agente LangGraph
│   └── tools.py          # Herramientas del agente (inventario, finanzas, agenda)
├── data/
│   ├── agenda.txt        # Archivo de agenda (generado automáticamente)
│   └── inventario.csv    # Datos de inventario
├── services/
│   ├── auth.py           # Registro y verificación de usuarios
│   ├── db.py             # Conexión y migración de PostgreSQL
│   └── history.py        # Persistencia del historial de chat
├── ui/
│   └── routes.py         # Rutas FastAPI
├── templates/            # Plantillas HTML (Jinja2)
├── static/               # CSS y JavaScript del frontend
├── run_ui.py             # Punto de entrada — interfaz web
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```
