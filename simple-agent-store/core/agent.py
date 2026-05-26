import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from core.tools import gestionar_inventario, analizar_finanzas, guardar_agenda, calcular_valor_inventario

load_dotenv()

def inicializar_agente():
    llm = ChatOpenAI(
        model="gpt-5.4-nano",
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY")
    )

    tools = [gestionar_inventario, analizar_finanzas, guardar_agenda, calcular_valor_inventario]

    # MemorySaver mantiene el historial en memoria para cada thread_id
    memory = MemorySaver()

    agent = create_react_agent(
        model=llm,
        tools=tools,
        checkpointer=memory,
        prompt="Eres BizManager AI, un asistente de negocios eficiente. Ayuda al usuario con el inventario, finanzas y agenda.",
    )

    return agent