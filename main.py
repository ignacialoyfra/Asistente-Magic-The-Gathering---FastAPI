from fastapi import FastAPI
from pydantic import BaseModel
from backend.app.ai.workflow import procesar_pregunta

app = FastAPI(title="Asistente Magic: The Gathering")

class ChatRequest(BaseModel):
    mensaje: str

class ChatResponse(BaseModel):
    respuesta: str

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    respuesta = procesar_pregunta(request.mensaje)
    return ChatResponse(respuesta=respuesta)

@app.get("/health")
def health():
    return {"status": "ok"}
