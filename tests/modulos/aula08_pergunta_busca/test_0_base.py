"""Aula 8 — a base: migrations sem perda de dados e reprocessar sem duplicar trechos.

ARQUIVO DO PROFESSOR: não altere. Estes testes já passam com a aula 7 pronta.
"""

import sqlite3
from contextlib import closing
from datetime import datetime

from app.ingestao.modelo import Documento, Situacao, Tentativa
from app.ingestao.repositorio import RepositorioDocumentosSQLite
from app.migracoes import aplicar_migracoes

TABELAS_NOVAS = {"sessao", "pergunta", "resposta", "citacao"}


def _tabelas(caminho_banco: str) -> set[str]:
    with closing(sqlite3.connect(caminho_banco)) as con:
        return {linha[0] for linha in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _versoes(caminho_banco: str) -> list[str]:
    with closing(sqlite3.connect(caminho_banco)) as con:
        return [linha[0] for linha in con.execute("SELECT versao FROM migracao ORDER BY versao")]


def test_migrations_nao_apagam_os_documentos_que_ja_existem(caminho_banco):
    # Um banco como o da aula 7: só as tabelas da ingestão, com um documento.
    repositorio = RepositorioDocumentosSQLite(caminho_banco)
    repositorio.adicionar(Documento(titulo="antigo.pdf", tipo="pdf", caminho="x.pdf"))

    aplicadas = aplicar_migracoes(caminho_banco)

    assert aplicadas == ["001_base", "002_sessao", "003_pergunta", "004_resposta", "005_citacao"]
    assert TABELAS_NOVAS <= _tabelas(caminho_banco)
    assert [d.titulo for d in repositorio.listar()] == ["antigo.pdf"]


def test_migrations_rodam_uma_vez_so(caminho_banco):
    aplicar_migracoes(caminho_banco)

    assert aplicar_migracoes(caminho_banco) == []
    assert len(_versoes(caminho_banco)) == 5


def test_reprocessar_nao_duplica_os_trechos(cliente, enviar, caminho_banco):
    documento = enviar("com_texto.pdf")
    assert documento["situacao"] == "disponivel"
    trechos_antes = documento["trechos"]

    # Força uma falha para poder reprocessar o mesmo documento.
    repositorio = RepositorioDocumentosSQLite(caminho_banco)
    salvo = repositorio.buscar(documento["id"])
    salvo.situacao = Situacao.FALHA
    salvo.tentativas.append(Tentativa(datetime.now(), "falha", "falha de teste"))
    repositorio.atualizar(salvo)

    r = cliente.post(f"/documentos/{documento['id']}/reprocessar")

    assert r.status_code == 200
    with closing(sqlite3.connect(caminho_banco)) as con:
        (quantos,) = con.execute(
            "SELECT COUNT(*) FROM trecho WHERE documento_id = ?", (documento["id"],)
        ).fetchone()
    assert quantos == trechos_antes
