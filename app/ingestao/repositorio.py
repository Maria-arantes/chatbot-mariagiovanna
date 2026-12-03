"""Repositório dos documentos: o padrão da aula 4, agora com três tabelas.

PRONTO: não faz parte da atividade. O schema será revisado na aula 12.
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
from typing import Protocol

from app.ingestao.modelo import Documento, Situacao, Tentativa, Trecho

SCHEMA = """
CREATE TABLE IF NOT EXISTS documento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    tipo TEXT NOT NULL,
    caminho TEXT NOT NULL,
    situacao TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tentativa (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    documento_id INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    data_hora TEXT NOT NULL,
    resultado TEXT NOT NULL,
    motivo_falha TEXT
);
CREATE TABLE IF NOT EXISTS trecho (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    documento_id INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    ordem INTEGER NOT NULL,
    texto TEXT NOT NULL
);
"""


class RepositorioDocumentos(Protocol):
    def adicionar(self, documento: Documento) -> Documento: ...
    def buscar(self, id: int) -> Documento | None: ...
    def listar(self) -> list[Documento]: ...
    def atualizar(self, documento: Documento) -> None: ...
    def remover(self, id: int) -> None: ...


class RepositorioDocumentosSQLite:
    def __init__(self, caminho_banco: str):
        self.caminho_banco = caminho_banco
        Path(caminho_banco).parent.mkdir(parents=True, exist_ok=True)  # cria dados/ se faltar
        with closing(self._conectar()) as con, con:
            con.executescript(SCHEMA)

    def _conectar(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.caminho_banco)
        con.execute("PRAGMA foreign_keys = ON")
        return con

    def adicionar(self, documento: Documento) -> Documento:
        with closing(self._conectar()) as con, con:
            cursor = con.execute(
                "INSERT INTO documento (titulo, tipo, caminho, situacao) VALUES (?, ?, ?, ?)",
                (documento.titulo, documento.tipo, documento.caminho, documento.situacao.value),
            )
            documento.id = cursor.lastrowid
            self._gravar_partes(con, documento)
        return documento

    def atualizar(self, documento: Documento) -> None:
        with closing(self._conectar()) as con, con:
            con.execute(
                "UPDATE documento SET titulo = ?, tipo = ?, caminho = ?, situacao = ? WHERE id = ?",
                (documento.titulo, documento.tipo, documento.caminho, documento.situacao.value, documento.id),
            )
            con.execute("DELETE FROM tentativa WHERE documento_id = ?", (documento.id,))
            con.execute("DELETE FROM trecho WHERE documento_id = ?", (documento.id,))
            self._gravar_partes(con, documento)

    def _gravar_partes(self, con: sqlite3.Connection, documento: Documento) -> None:
        con.executemany(
            "INSERT INTO tentativa (documento_id, data_hora, resultado, motivo_falha) VALUES (?, ?, ?, ?)",
            [(documento.id, t.data_hora.isoformat(), t.resultado, t.motivo_falha) for t in documento.tentativas],
        )
        con.executemany(
            "INSERT INTO trecho (documento_id, ordem, texto) VALUES (?, ?, ?)",
            [(documento.id, t.ordem, t.texto) for t in documento.trechos],
        )

    def buscar(self, id: int) -> Documento | None:
        with closing(self._conectar()) as con:
            linha = con.execute(
                "SELECT id, titulo, tipo, caminho, situacao FROM documento WHERE id = ?", (id,)
            ).fetchone()
            if linha is None:
                return None
            return self._montar(con, linha)

    def listar(self) -> list[Documento]:
        with closing(self._conectar()) as con:
            linhas = con.execute("SELECT id, titulo, tipo, caminho, situacao FROM documento ORDER BY id").fetchall()
            return [self._montar(con, linha) for linha in linhas]

    def remover(self, id: int) -> None:
        with closing(self._conectar()) as con, con:
            con.execute("DELETE FROM documento WHERE id = ?", (id,))

    def _montar(self, con: sqlite3.Connection, linha: tuple) -> Documento:
        id, titulo, tipo, caminho, situacao = linha
        tentativas = [
            Tentativa(datetime.fromisoformat(d), r, m)
            for d, r, m in con.execute(
                "SELECT data_hora, resultado, motivo_falha FROM tentativa WHERE documento_id = ? ORDER BY id", (id,)
            )
        ]
        trechos = [
            Trecho(o, t)
            for o, t in con.execute("SELECT ordem, texto FROM trecho WHERE documento_id = ? ORDER BY ordem", (id,))
        ]
        return Documento(titulo, tipo, caminho, id, Situacao(situacao), trechos, tentativas)
