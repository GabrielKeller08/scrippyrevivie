"""FastAPI Application - Sistema de Classificação de Resíduos"""

from fastapi import FastAPI
from app.routes import search
from app.routes import pdf_parser

app = FastAPI(
    title="ReviveAmbiental - Classificação de Resíduos",
    description="Sistema Automatizado de Classificação de Resíduos ABNT NBR 10004:2024",
    version="0.1.0"
)

# Include routers
app.include_router(search.router, tags=["Semantic Search"])
app.include_router(pdf_parser.router, tags=["PDF Parser"])

@app.get("/")
async def root():
    return {"message": "ReviveAmbiental - Sistema de Classificação de Resíduos"}

@app.get("/health")
async def health():
    return {"status": "ok"}
