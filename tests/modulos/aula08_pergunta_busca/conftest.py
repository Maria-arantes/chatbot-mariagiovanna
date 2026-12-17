"""Fixtures da aula 8. ARQUIVO DO PROFESSOR: não altere.

Usa os arquivos de exemplo da aula 6 (tests/modulos/aula06_ingestao/arquivos/).
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import criar_app
from app.pergunta.modelo import TrechoEncontrado
from app.pergunta.repositorio import RepositorioConversaSQLite

ARQUIVOS = Path(__file__).parent.parent / "aula06_ingestao" / "arquivos"


@pytest.fixture
def caminho_banco(tmp_path) -> str:
    """Banco SQLite novo e vazio para cada teste."""
    return str(tmp_path / "teste.db")


@pytest.fixture
def pasta_dados(tmp_path) -> Path:
    """Pasta temporária onde a aplicação guarda os arquivos enviados."""
    return tmp_path / "dados"


@pytest.fixture
def cliente(caminho_banco, pasta_dados):
    """Cliente HTTP ligado a um banco e a uma pasta de dados temporários."""
    with TestClient(criar_app(caminho_banco=caminho_banco, pasta_dados=str(pasta_dados))) as c:
        yield c


@pytest.fixture
def repositorio(caminho_banco) -> RepositorioConversaSQLite:
    """O repositório da conversa, no mesmo banco temporário do cliente."""
    return RepositorioConversaSQLite(caminho_banco)


@pytest.fixture
def enviar(cliente):
    """Envia um arquivo de exemplo pela API (aula 6) e devolve o JSON: enviar("com_texto.pdf")."""

    def _enviar(nome: str) -> dict:
        with open(ARQUIVOS / nome, "rb") as f:
            r = cliente.post("/documentos", files={"arquivo": (nome, f)})
        assert r.status_code == 201, "o enviar da aula 6 precisa funcionar antes"
        return r.json()

    return _enviar


class FonteFalsa:
    """Dublê do repositório para a busca: devolve sempre os mesmos trechos."""

    def __init__(self, textos: list[str]):
        self.trechos = [
            TrechoEncontrado(documento_id=1, titulo="receitas.pdf", ordem=i, texto=t)
            for i, t in enumerate(textos, start=1)
        ]

    def trechos_disponiveis(self) -> list[TrechoEncontrado]:
        return list(self.trechos)


@pytest.fixture
def fonte_falsa():
    """Cria uma FonteFalsa com os textos dados: fonte_falsa(["texto 1", "texto 2"])."""
    return FonteFalsa
