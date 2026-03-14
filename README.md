# 🧙‍♂️ MTG Assistant — Asistente IA para Magic: The Gathering

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/LangGraph-0.4+-purple" />
  <img src="https://img.shields.io/badge/AWS_Bedrock-Claude_3.5_Haiku-orange?logo=amazonaws" />
  <img src="https://img.shields.io/badge/Licencia-MIT-green" />
</p>

Chatbot inteligente que responde preguntas sobre cartas de **Magic: The Gathering** usando un pipeline multi-agente con validación de entrada y salida. Construido con FastAPI, LangGraph y Claude 3.5 Haiku (AWS Bedrock).

---

## 📋 Tabla de Contenidos

- [Características](#-características)
- [Arquitectura](#-arquitectura)
- [Flujo del Workflow](#-flujo-del-workflow)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Tech Stack](#-tech-stack)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [API Endpoints](#-api-endpoints)
- [Agentes en Detalle](#-agentes-en-detalle)
- [Licencia](#-licencia)

---

## ✨ Características

- 🔍 **Búsqueda de cartas** por nombre (con fuzzy matching), filtros avanzados o aleatoria
- 🛡️ **Doble validación**: evalúa la pregunta del usuario Y la respuesta generada
- 🤖 **3 agentes especializados** orquestados con LangGraph
- 🌐 **Datos en tiempo real** desde la API de [Scryfall](https://scryfall.com/)
- 🇪🇸 **Respuestas en español**
- 📦 **Dev Container** listo para desarrollo inmediato

---

## 🏗️ Arquitectura

```
┌─────────────┐       ┌──────────────┐       ┌─────────────────────────────────┐
│   Cliente    │──────▶│   FastAPI     │──────▶│     LangGraph Workflow          │
│  (HTTP)      │◀──────│   /chat       │◀──────│  (Orquestador multi-agente)     │
└─────────────┘       └──────────────┘       └────────┬──────────┬─────────────┘
                                                      │          │
                                              ┌───────▼──┐  ┌───▼──────────┐
                                              │ Agente    │  │ Agente       │
                                              │ Evaluador │  │ Respuesta    │
                                              │ (Claude)  │  │ (Claude +    │
                                              └───────────┘  │  Tools)      │
                                                             └──────┬───────┘
                                                                    │
                                                             ┌──────▼───────┐
                                                             │  Scryfall    │
                                                             │  API 🃏      │
                                                             └──────────────┘
```

---

## 🔄 Flujo del Workflow

El corazón del sistema es un **grafo de estados** (LangGraph) que orquesta todo el pipeline:

```mermaid
graph TD
    A([🟢 Inicio]) --> B{Evaluar Pregunta}
    B -->|❌ No es sobre MTG| C[Rechazar Pregunta]
    B -->|✅ Es sobre MTG| D[Generar Respuesta]
    D --> E{Evaluar Respuesta}
    E -->|❌ Respuesta inválida| F[Rechazar Respuesta]
    E -->|✅ Respuesta válida| G[Respuesta OK]
    C --> H([🔴 FIN])
    F --> H
    G --> H

    style A fill:#4CAF50,color:#fff
    style H fill:#f44336,color:#fff
    style B fill:#FF9800,color:#fff
    style E fill:#FF9800,color:#fff
    style C fill:#e57373,color:#fff
    style F fill:#e57373,color:#fff
    style G fill:#81C784,color:#fff
    style D fill:#64B5F6,color:#fff
```

### Diagrama de secuencia

```mermaid
sequenceDiagram
    actor U as Usuario
    participant F as FastAPI
    participant W as LangGraph Workflow
    participant AE as Agente Evaluador
    participant AR as Agente Respuesta
    participant AV as Agente Validador
    participant S as Scryfall API

    U->>F: POST /chat {"mensaje": "¿Qué hace Black Lotus?"}
    F->>W: procesar_pregunta(mensaje)
    W->>AE: evaluar_pregunta(mensaje)
    AE-->>W: {valida: true, score: 0.95}

    W->>AR: generar_respuesta(mensaje)
    AR->>S: GET /cards/named?fuzzy=Black Lotus
    S-->>AR: {name, type, oracle_text, ...}
    AR-->>W: respuesta generada

    W->>AV: evaluar_respuesta(respuesta)
    AV-->>W: {valida: true, score: 0.92}

    W-->>F: respuesta_final
    F-->>U: {"respuesta": "Black Lotus es..."}
```

---

## 📁 Estructura del Proyecto

```
mtg-assistant/
├── main.py                              # Punto de entrada FastAPI
├── backend/
│   └── app/
│       └── ai/
│           ├── workflow.py              # Grafo LangGraph (orquestador)
│           └── agents/
│               ├── agent_evaluate_question.py   # Clasifica si la pregunta es sobre MTG
│               ├── agent_evaluate_response.py   # Valida la respuesta generada
│               └── agent_response.py            # Genera respuestas con tools
├── .devcontainer/
│   ├── Dockerfile                       # Imagen Docker con todas las dependencias
│   └── devcontainer.json                # Configuración del dev container
├── LICENSE                              # MIT
└── README.md
```

---

## 🛠️ Tech Stack

| Componente | Tecnología |
|---|---|
| Framework Web | FastAPI + Uvicorn |
| Modelo LLM | Claude 3.5 Haiku (AWS Bedrock) |
| Orquestación IA | LangGraph (grafo de estados) |
| Framework Agentes | DeepAgents + LangChain |
| API de Cartas | [Scryfall](https://scryfall.com/docs/api) |
| Validación | Pydantic v2 |
| HTTP Client | httpx |
| Contenedores | Docker (Dev Container) |
| Python | 3.12 |

---

## 🚀 Instalación

### Opción 1: Dev Container (recomendado)

1. Abre el proyecto en VS Code
2. Instala la extensión **Dev Containers**
3. Ejecuta `Dev Containers: Reopen in Container`
4. El entorno se configura automáticamente

### Opción 2: Local

```bash
# Clonar el repositorio
git clone <url-del-repo>
cd mtg-assistant

# Instalar dependencias
pip install fastapi uvicorn httpx pydantic \
    langchain langchain-core langchain-community langgraph \
    langchain-aws boto3 deepagents

# Configurar credenciales AWS
export AWS_DEFAULT_REGION=us-east-1
# Configurar tus credenciales de AWS Bedrock

# Ejecutar
uvicorn main:app --reload
```

El servidor estará disponible en `http://localhost:8000`

---

## 💬 Uso

### Ejemplo con cURL

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"mensaje": "¿Qué hace la carta Black Lotus?"}'
```

### Respuesta

```json
{
  "respuesta": "Black Lotus es un artefacto legendario con costo de mana {0}. Su habilidad permite sacrificarlo para añadir tres manas de cualquier color..."
}
```

### Más ejemplos

| Pregunta | Tipo de búsqueda |
|---|---|
| `"¿Qué hace Black Lotus?"` | Búsqueda por nombre (fuzzy) |
| `"Dame criaturas rojas con haste"` | Búsqueda con filtros Scryfall |
| `"Dame una carta al azar"` | Carta aleatoria |
| `"¿Cuáles son las mejores criaturas legendarias?"` | Búsqueda con filtros |
| `"¿Cuál es la capital de Francia?"` | ❌ Rechazada (no es sobre MTG) |

---

## 📡 API Endpoints

| Método | Ruta | Descripción | Body |
|---|---|---|---|
| `POST` | `/chat` | Enviar pregunta al asistente | `{"mensaje": "string"}` |
| `GET` | `/health` | Health check | — |

### Schemas

```python
# Request
class ChatRequest(BaseModel):
    mensaje: str

# Response
class ChatResponse(BaseModel):
    respuesta: str
```

---

## 🤖 Agentes en Detalle

### 1. Agente Evaluador de Pregunta
> `agent_evaluate_question.py`

Clasifica si la pregunta del usuario está relacionada con Magic: The Gathering.

- **Modelo**: Claude 3.5 Haiku
- **Salida estructurada** (Pydantic):
  ```python
  class QuestionReport(BaseModel):
      analysis: str    # Análisis textual
      score: float     # Score semántico (0.0 - 1.0)
      response_final: bool  # True = relacionada con MTG
  ```
- Si retorna `False` → el workflow rechaza la pregunta inmediatamente

### 2. Agente de Respuesta
> `agent_response.py`

Genera la respuesta usando herramientas (tools) para consultar la API de Scryfall.

- **Modelo**: Claude 3.5 Haiku
- **Tools disponibles**:

| Tool | Descripción | Ejemplo |
|---|---|---|
| `search_card` | Busca carta por nombre (fuzzy) | `"Black Lotus"` |
| `search_cards` | Busca con filtros Scryfall | `"c:red t:creature o:haste"` |
| `search_random` | Carta aleatoria | — |

### 3. Agente Evaluador de Respuesta
> `agent_evaluate_response.py`

Valida que la respuesta generada sea contenido válido sobre MTG.

- **Modelo**: Claude 3.5 Haiku
- **Misma salida estructurada** que el evaluador de pregunta
- Si retorna `False` → el workflow devuelve un mensaje de error controlado

---

## 📊 Diagrama de componentes

```mermaid
graph LR
    subgraph "FastAPI"
        EP["/chat endpoint"]
        HP["/health endpoint"]
    end

    subgraph "LangGraph Workflow"
        N1["evaluar_pregunta"]
        N2["responder"]
        N3["evaluar_respuesta"]
        N4["respuesta_ok"]
        N5["rechazar_pregunta"]
        N6["rechazar_respuesta"]
    end

    subgraph "Agentes (DeepAgents + Claude)"
        A1["Clasificador de Pregunta"]
        A2["Generador de Respuesta"]
        A3["Clasificador de Respuesta"]
    end

    subgraph "Tools"
        T1["🔍 search_card"]
        T2["🔍 search_cards"]
        T3["🎲 search_random"]
    end

    subgraph "Externo"
        SC["Scryfall API"]
        BR["AWS Bedrock"]
    end

    EP --> N1
    N1 --> A1
    N2 --> A2
    N3 --> A3
    A1 --> BR
    A2 --> BR
    A3 --> BR
    A2 --> T1 & T2 & T3
    T1 & T2 & T3 --> SC
```

---

## 📄 Licencia

Este proyecto está bajo la licencia **MIT**. Ver [LICENSE](LICENSE) para más detalles.

---

<p align="center">
  Hecho con 🧙‍♂️ y ☕ — <i>Que el maná esté contigo</i>
</p>
