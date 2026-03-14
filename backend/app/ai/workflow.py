from langgraph.graph import StateGraph, END
from typing import TypedDict

from backend.app.ai.agents.agent_evaluate_question import get_classifier_question_user
from backend.app.ai.agents.agent_response import get_response_user
from backend.app.ai.agents.agent_evaluate_response import get_classifier_question_user as get_classifier_response

class Estado(TypedDict):
    pregunta: str
    pregunta_valida: bool
    respuesta_agente: str
    respuesta_valida: bool
    respuesta_final: str


################################### NODOS ###################################

def nodo_evaluar_pregunta(state: Estado) -> Estado:
    print("Evaluando pregunta")
    es_valida = get_classifier_question_user(state["pregunta"])
    return {"pregunta_valida":es_valida}

def nodo_responder(state: Estado) -> Estado:
    print("Generando respuesta")
    result = get_response_user(state["pregunta"])
    if result:
        respuesta = result["messages"][-1].content
    else:
        respuesta = "Error al generar la respuesta"
    return {"respuesta_agente":respuesta}

def nodo_evaluar_respuesta(state: Estado) -> Estado:
    print("Evaluando respuesta")
    es_valida = get_classifier_response(state["respuesta_agente"])
    return {"respuesta_valida":es_valida}

def nodo_respuesta_ok(state:Estado) -> Estado:
    return {"respuesta_final":state["respuesta_agente"]}

def nodo_rechazar_pregunta(state: Estado) -> Estado:
    return {
        "respuesta_final":"Sólo puedo ayudarte con temas de Magic: The Gathering."
    }

def nodo_rechazar_respuesta(state: Estado) -> Estado:
    return {
        "respuesta_final":"No pude generar una respuesta válida sobre Magic: The Gathering."
    }

def decidir_pregunta(state: Estado) -> str:
    if state["pregunta_valida"]:
        return "responder"
    return "rechazar_pregunta"

def decidir_respuesta(state: Estado) -> str:
    if state["pregunta_valida"]:
        return "respuesta_ok"
    return "rechazar_respuesta"


graph = StateGraph(Estado)

# Agregar nodos
graph.add_node("evaluar_pregunta", nodo_evaluar_pregunta)
graph.add_node("responder", nodo_responder)
graph.add_node("evaluar_respuesta", nodo_evaluar_respuesta)
graph.add_node("respuesta_ok", nodo_respuesta_ok)
graph.add_node("rechazar_pregunta", nodo_rechazar_pregunta)
graph.add_node("rechazar_respuesta", nodo_rechazar_respuesta)

# Punto de entrada
graph.set_entry_point("evaluar_pregunta")

# Conexiones condicionales
graph.add_conditional_edges("evaluar_pregunta", decidir_pregunta, {
    "responder": "responder",
    "rechazar_pregunta": "rechazar_pregunta",
})

graph.add_edge("responder", "evaluar_respuesta")

graph.add_conditional_edges("evaluar_respuesta", decidir_respuesta, {
    "respuesta_ok": "respuesta_ok",
    "rechazar_respuesta": "rechazar_respuesta",
})

# Todos los finales van a END
graph.add_edge("respuesta_ok", END)
graph.add_edge("rechazar_pregunta", END)
graph.add_edge("rechazar_respuesta", END)

# Compilar
workflow = graph.compile()


# 5. FUNCIÓN PARA USAR DESDE FASTAPI
def procesar_pregunta(pregunta: str) -> str:
    resultado = workflow.invoke({"pregunta": pregunta})
    return resultado["respuesta_final"]
