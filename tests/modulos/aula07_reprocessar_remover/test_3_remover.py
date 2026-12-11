"""Remover documento [RF17]: aluno 3 (TODOs 11 e 12).

Regras 5 e 6 do slide "O que o código precisa respeitar".
Onde: servico.py (remover) e rotas.py (DELETE /documentos/{id}).
ARQUIVO DO PROFESSOR: não altere.
"""

import pytest

from app.ingestao.modelo import Documento, TransicaoInvalidaError
from app.ingestao.repositorio import RepositorioDocumentosSQLite
from app.ingestao.servico import DocumentoNaoEncontradoError, ServicoIngestao


def test_remover_documento_disponivel_some_da_lista(enviar, cliente):  # regras 5 e 6
    doc = enviar("com_texto.pdf")
    r = cliente.delete(f"/documentos/{doc['id']}")
    assert r.status_code == 204
    assert cliente.get("/documentos").json() == []


def test_remover_documento_com_falha(enviar, cliente):  # regra 5
    doc = enviar("escaneado.pdf")
    assert cliente.delete(f"/documentos/{doc['id']}").status_code == 204
    assert cliente.get("/documentos").json() == []


def test_remover_documento_que_nao_existe(cliente):
    r = cliente.delete("/documentos/999")
    assert r.status_code == 404
    assert "não existe" in r.json()["detail"]  # o 404 vem do serviço, não da falta da rota


def test_remover_documento_em_processamento_e_recusado(caminho_banco, pasta_dados):  # regra 5
    repositorio = RepositorioDocumentosSQLite(caminho_banco)
    doc = repositorio.adicionar(Documento(titulo="manual.pdf", tipo="pdf"))  # ainda "enviado"
    servico = ServicoIngestao(repositorio, pasta_dados)
    with pytest.raises(TransicaoInvalidaError):
        servico.remover(doc.id)
    with pytest.raises(DocumentoNaoEncontradoError):
        servico.remover(999)
