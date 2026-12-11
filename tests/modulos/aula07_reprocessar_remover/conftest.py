"""Fixtures da aula 7. ARQUIVO DO PROFESSOR: não altere.

Usa os arquivos de exemplo da aula 6 (tests/modulos/aula06_ingestao/arquivos/).
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import criar_app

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
def enviar(cliente):
    """Envia um arquivo de exemplo pela API e devolve o JSON: enviar("escaneado.pdf")."""

    def _enviar(nome: str) -> dict:
        with open(ARQUIVOS / nome, "rb") as f:
            r = cliente.post("/documentos", files={"arquivo": (nome, f)})
        assert r.status_code == 201, "o enviar da aula 6 precisa funcionar antes"
        return r.json()

    return _enviar
