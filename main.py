from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(
    title="Emprego Fácil",
    description="Plataforma de empregos e currículos"
)

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "index.html"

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
    if not HTML_FILE.exists():
        return {
            "erro": "Arquivo index.html não encontrado"
        }

    return FileResponse(HTML_FILE)


@app.get("/status")
def status():
    return {
        "online": True,
        "aplicativo": "Emprego Fácil",
        "versao": "1.0"
    }


@app.post("/curriculo")
def criar_curriculo(candidato: Candidato):
    return {
        "sucesso": True,
        "mensagem": "Dados recebidos com sucesso!",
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
        },
        {
            "cargo": "Atendente",
            "cidade": "Belo Horizonte",
            "tipo": "Primeiro emprego"
        },
        {
            "cargo": "Auxiliar administrativo",
            "cidade": "Contagem",
            "tipo": "Tempo integral"
        }
    ]
