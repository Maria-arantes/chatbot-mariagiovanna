"""Repositório da conversa: sessões, perguntas, respostas e citações.

PRONTO: não faz parte da atividade. As tabelas vêm das migrations (migracoes/).
"""

import sqlite3
from contextlib import closing
from datetime import datetime

from app.migracoes import aplicar_migracoes
from app.pergunta.modelo import Citacao, Mensagem, Sessao, TrechoEncontrado


class RepositorioConversaSQLite:
    def __init__(self, caminho_banco: str):
        self.caminho_banco = caminho_banco
        aplicar_migracoes(caminho_banco)  # garante as tabelas (não repete o que já rodou)

    def _conectar(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.caminho_banco)
        con.execute("PRAGMA foreign_keys = ON")
        return con

    # --- sessão ---------------------------------------------------------
    def criar_sessao(self, agora: datetime) -> Sessao:
        with closing(self._conectar()) as con, con:
            cursor = con.execute(
                "INSERT INTO sessao (criada_em, ultima_mensagem_em) VALUES (?, ?)",
                (agora.isoformat(), agora.isoformat()),
            )
            return Sessao(cursor.lastrowid, agora, agora)

    def buscar_sessao(self, id: int) -> Sessao | None:
        with closing(self._conectar()) as con:
            linha = con.execute(
                "SELECT id, criada_em, ultima_mensagem_em FROM sessao WHERE id = ?", (id,)
            ).fetchone()
        if linha is None:
            return None
        return Sessao(linha[0], datetime.fromisoformat(linha[1]), datetime.fromisoformat(linha[2]))

    # --- pergunta, resposta e citações ------------------------------------
    def registrar(
        self, sessao_id: int, pergunta: str, resposta: str, citacoes: list[Citacao], agora: datetime
    ) -> None:
        """Grava a pergunta, a resposta e as citações, e atualiza a última mensagem da sessão."""
        with closing(self._conectar()) as con, con:
            id_pergunta = con.execute(
                "INSERT INTO pergunta (sessao_id, texto, data_hora) VALUES (?, ?, ?)",
                (sessao_id, pergunta, agora.isoformat()),
            ).lastrowid
            id_resposta = con.execute(
                "INSERT INTO resposta (pergunta_id, texto) VALUES (?, ?)", (id_pergunta, resposta)
            ).lastrowid
            con.executemany(
                "INSERT INTO citacao (resposta_id, documento_id, trecho_ordem) VALUES (?, ?, ?)",
                [(id_resposta, c.documento_id, c.ordem) for c in citacoes],
            )
            con.execute(
                "UPDATE sessao SET ultima_mensagem_em = ? WHERE id = ?", (agora.isoformat(), sessao_id)
            )

    def historico(self, sessao_id: int) -> list[Mensagem]:
        """As perguntas e respostas da sessão, na ordem em que foram feitas."""
        with closing(self._conectar()) as con:
            linhas = con.execute(
                """SELECT r.id, p.texto, r.texto FROM pergunta p
                   JOIN resposta r ON r.pergunta_id = p.id
                   WHERE p.sessao_id = ? ORDER BY p.id""",
                (sessao_id,),
            ).fetchall()
            mensagens = []
            for id_resposta, pergunta, resposta in linhas:
                citacoes = [
                    Citacao(doc_id, titulo, ordem, texto or "")
                    for doc_id, titulo, ordem, texto in con.execute(
                        """SELECT c.documento_id, d.titulo, c.trecho_ordem, t.texto FROM citacao c
                           JOIN documento d ON d.id = c.documento_id
                           LEFT JOIN trecho t ON t.documento_id = c.documento_id AND t.ordem = c.trecho_ordem
                           WHERE c.resposta_id = ? ORDER BY c.id""",
                        (id_resposta,),
                    )
                ]
                mensagens.append(Mensagem(pergunta, resposta, citacoes))
        return mensagens

    # --- trechos para a busca ---------------------------------------------
    def trechos_disponiveis(self) -> list[TrechoEncontrado]:
        """Os trechos dos documentos disponíveis, em ordem de documento e de trecho."""
        with closing(self._conectar()) as con:
            linhas = con.execute(
                """SELECT d.id, d.titulo, t.ordem, t.texto FROM trecho t
                   JOIN documento d ON d.id = t.documento_id
                   WHERE d.situacao = 'disponivel' ORDER BY d.id, t.ordem"""
            ).fetchall()
        return [TrechoEncontrado(*linha) for linha in linhas]
