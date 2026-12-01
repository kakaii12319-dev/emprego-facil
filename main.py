from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Emprego Fácil")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Candidato(BaseModel):
    nome: str
    telefone: str
    cidade: str
    profissao: str
    escolaridade: str
    experiencia: str

@app.get("/")
def inicio():
    return {
        "app": "Emprego Fácil",
        "status": "Online",
        "mensagem": "Seu próximo emprego começa aqui!"
    }

@app.get("/status")
def status():
    return {"online": True}

@app.post("/curriculo")
def criar_curriculo(candidato: Candidato):
    return {
        "sucesso": True,
        "mensagem": "Currículo recebido!",
        "dados": candidato.model_dump()
    }

@app.get("/vagas")
def listar_vagas():
    return [
        {
            "cargo": "Ajudante geral",
            "cidade": "Sete Lagoas",
            "tipo": "Sem experiência"
        },
        {
            "cargo": "Auxiliar de produção",
            "cidade": "Sete Lagoas",
            "tipo": "Tempo integral"
        }
    ]
