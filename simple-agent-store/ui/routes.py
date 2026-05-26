import os
import uuid
import asyncio
from pathlib import Path

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel

from core.agent import inicializar_agente
from services.auth import register_user, verify_user
from services.history import guardar_turno, cargar_historial, obtener_sesiones

# ── App setup ──────────────────────────────────────────────────────────────
app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ.get("SECRET_KEY", "biz-agent-dev-secret-change-in-prod"),
)

BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

biz_agent = inicializar_agente()


# ── Schemas ────────────────────────────────────────────────────────────────
class ChatPayload(BaseModel):
    message: str
    session_id: str = "default"


# ── Helpers ────────────────────────────────────────────────────────────────
def _require_user(request: Request) -> str:
    username = request.session.get("username")
    if not username:
        raise HTTPException(status_code=401, detail="No autorizado")
    return username


# ── Auth routes ────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    if request.session.get("username"):
        return RedirectResponse(url="/chat")
    return RedirectResponse(url="/login")


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if request.session.get("username"):
        return RedirectResponse(url="/chat")
    return templates.TemplateResponse(request, "login.html")


@app.post("/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    if verify_user(username, password):
        request.session["username"] = username
        return RedirectResponse(url="/chat", status_code=303)
    return templates.TemplateResponse(
        request,
        "login.html",
        context={"error": "Usuario o contraseña incorrectos.", "active_tab": "login"},
        status_code=400,
    )


@app.post("/register")
async def register(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    success, msg = register_user(username, password)
    return templates.TemplateResponse(
        request,
        "login.html",
        context={
            "success": msg if success else None,
            "error": None if success else msg,
            "active_tab": "register",
        },
        status_code=200 if success else 400,
    )


@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login")


# ── Chat page ──────────────────────────────────────────────────────────────
@app.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    username = request.session.get("username")
    if not username:
        return RedirectResponse(url="/login")
    sessions = obtener_sesiones(username)
    return templates.TemplateResponse(
        request,
        "chat.html",
        context={"username": username, "sessions": sessions},
    )


# ── API ────────────────────────────────────────────────────────────────────
@app.post("/api/send")
async def send_message(request: Request, payload: ChatPayload):
    username = _require_user(request)
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Mensaje vacío")

    session_id = payload.session_id
    config = {"configurable": {"thread_id": f"{username}_{session_id}"}}

    # Run synchronous agent in thread so we don't block the event loop
    try:
        resultado = await asyncio.to_thread(
            biz_agent.invoke, {"messages": [("human", message)]}, config
        )
        respuesta = resultado["messages"][-1].content
    except Exception as exc:
        # Surface a friendly error to the UI without crashing the server
        error_msg = str(exc)
        if "AuthenticationError" in type(exc).__name__ or "invalid_api_key" in error_msg:
            respuesta = "⚠️ Error de autenticación con el modelo de IA. Verifica que el API key en el archivo `.env` sea válido."
        else:
            respuesta = f"⚠️ Error al procesar tu mensaje: {error_msg}"

    guardar_turno(username, session_id, message, respuesta)

    sessions = obtener_sesiones(username)
    return JSONResponse({
        "response": respuesta,
        "sessions": [{"id": s[0], "title": s[1]} for s in sessions],
    })


@app.get("/api/history/{session_id}")
async def get_history(session_id: str, request: Request):
    username = _require_user(request)
    history = cargar_historial(username, session_id)
    return JSONResponse({"history": history})


@app.post("/api/sessions")
async def new_session(request: Request):
    _require_user(request)
    return JSONResponse({"session_id": str(uuid.uuid4())})
