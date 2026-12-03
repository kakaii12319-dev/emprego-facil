
from pathlib import Path
from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)

app = FastAPI(title="Emprego Fácil")

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "index.html"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Candidato(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str = Field(min_length=8, max_length=30)
    cidade: str = Field(min_length=2, max_length=100)
    profissao: str = Field(min_length=2, max_length=100)
    escolaridade: str = Field(min_length=2, max_length=100)
    experiencia: str = Field(min_length=2, max_length=500)


@app.get("/")
def inicio():
    return FileResponse(HTML_FILE)


@app.get("/vagas.html")
def pagina_resultados():
    return FileResponse(BASE_DIR / "vagas.html")


@app.get("/status")
def status():
    return {
        "online": True,
        "aplicativo": "Emprego Fácil"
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


@app.post("/curriculo/pdf")
def gerar_curriculo(candidato: Candidato):

    buffer = BytesIO()

    documento = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2*cm,
        leftMargin=2*cm,
        topMargin=2*cm,
        bottomMargin=2*cm
    )

    estilos = getSampleStyleSheet()

    titulo = ParagraphStyle(
        "Titulo",
        parent=estilos["Title"],
        fontSize=23,
        textColor=colors.HexColor("#102D50"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitulo = ParagraphStyle(
        "Subtitulo",
        parent=estilos["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    secao = ParagraphStyle(
        "Secao",
        parent=estilos["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#2563EB"),
        spaceBefore=14,
        spaceAfter=7
    )

    texto = ParagraphStyle(
        "Texto",
        parent=estilos["Normal"],
        fontSize=10,
        leading=16,
        textColor=colors.HexColor("#334155")
    )

    nome = escape(candidato.nome)
    telefone = escape(candidato.telefone)
    cidade = escape(candidato.cidade)
    profissao = escape(candidato.profissao)
    escolaridade = escape(candidato.escolaridade)
    experiencia = escape(candidato.experiencia)

    conteudo = []

    conteudo.append(Paragraph(nome, titulo))
    conteudo.append(
        Paragraph(
            f"{telefone} | {cidade}",
            subtitulo
        )
    )

    conteudo.append(HRFlowable(
        width="100%",
        color=colors.HexColor("#2563EB"),
        thickness=2
    ))

    conteudo.append(Paragraph(
        "OBJETIVO PROFISSIONAL",
        secao
    ))

    conteudo.append(Paragraph(
        f"Busco uma oportunidade na área de "
        f"{profissao}, com interesse em aprender, "
        f"desenvolver minhas habilidades e contribuir "
        f"com a empresa.",
        texto
    ))

    conteudo.append(Paragraph(
        "ESCOLARIDADE",
        secao
    ))

    conteudo.append(Paragraph(
        escolaridade,
        texto
    ))

    conteudo.append(Paragraph(
        "EXPERIÊNCIA PROFISSIONAL",
        secao
    ))

    conteudo.append(Paragraph(
        experiencia,
        texto
    ))

    conteudo.append(Spacer(1, 25))

    conteudo.append(Paragraph(
        "Currículo gerado pelo Emprego Fácil",
        ParagraphStyle(
            "Rodape",
            parent=texto,
            alignment=TA_CENTER,
            fontSize=8,
            textColor=colors.grey
        )
    ))

    documento.build(conteudo)

    pdf = buffer.getvalue()
    buffer.close()

    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            'attachment; filename="curriculo-emprego-facil.pdf"'
        }
    )
