"""Ponto de entrada do assistente de dúvidas.

Este é o esqueleto do projeto: só sobe a API e a página de chat.
As regras de negócio entram módulo a módulo: a aula 6 trouxe a ingestão.

Para rodar:  py -m uvicorn app.main:app --reload
"""

import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.ingestao.rotas import rotas as rotas_documentos

PASTA = Path(__file__).parent


def criar_app(caminho_banco: str | None = None, pasta_dados: str | None = None) -> FastAPI:
    """Monta a aplicação.

    Recebe o caminho do banco SQLite e a pasta dos arquivos enviados em vez de
    fixá-los no código: assim os testes usam um banco e uma pasta temporários
    e nunca tocam nos de verdade.
    """
    app = FastAPI(title="Assistente de dúvidas")
    # Tudo o que a aplicação gera fica em dados/ (fora do Git):
    #   dados/chatbot.db     o banco SQLite
    #   dados/documentos/    os arquivos enviados
    dados = Path(os.environ.get("CHATBOT_DADOS", "dados"))
    app.state.caminho_banco = caminho_banco or str(dados / "chatbot.db")
    app.state.pasta_dados = pasta_dados or str(dados / "documentos")
    app.include_router(rotas_documentos)

    @app.get("/", response_class=HTMLResponse)
    def pagina() -> str:
        return (PASTA / "pagina.html").read_text(encoding="utf-8")

    @app.get("/saude")
    def saude() -> dict:
        return {"status": "ok"}

    return app


app = criar_app()
