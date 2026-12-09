"""Fixtures da aula 6. ARQUIVO DO PROFESSOR: não altere."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import criar_app

ARQUIVOS = Path(__file__).parent / "arquivos"


@pytest.fixture
def arquivos() -> Path:
    """Pasta com os arquivos de exemplo (PDF com texto, escaneado, HTML...)."""
    return ARQUIVOS


@pytest.fixture
def caminho_banco(tmp_path) -> str:
    """Banco SQLite novo e vazio para cada teste (não depende de tests/conftest.py)."""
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
def enviar(cliente, arquivos):
    """Envia um arquivo de exemplo pela API: enviar("com_texto.pdf")."""

    def _enviar(nome: str):
        with open(arquivos / nome, "rb") as f:
            return cliente.post("/documentos", files={"arquivo": (nome, f)})

    return _enviar
