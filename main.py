from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from tools.support_chat import chat

app = FastAPI(title="Ecommerce Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    session_id: str
    message: str
    mode: str = "agent"
    k: int = 3
    model: str = "gpt-4o-mini"

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/chat")
def chat_api(req: ChatRequest):
    return chat(
        session_id=req.session_id,
        message=req.message,
        mode=req.mode,
        k=req.k,
        model=req.model,
    )
