"""Validação final da aula 8: o sistema faz, no banco de verdade, o que os requisitos pedem?

PRONTO: não faz parte da atividade.

    py -m scripts.validar

Roda na main, depois do merge, com os documentos carregados (py -m scripts.carregar_fontes).
Usa o banco de verdade (dados/chatbot.db): cria uma sessão de validação, faz duas perguntas
e confere as respostas, as citações, o histórico e as tabelas. Não precisa do uvicorn rodando.
Tire um print do resultado e cole no PR da aula (ou entregue no Classroom).
"""

import os
import re
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import criar_app
from app.pergunta.busca import palavras

VERSOES = ["001_base", "002_sessao", "003_pergunta", "004_resposta", "005_citacao"]
TABELAS = ["documento", "trecho", "sessao", "pergunta", "resposta", "citacao", "migracao"]

resultados: list[bool] = []


def conferir(numero: int, descricao: str, ok: bool, detalhe: str = "") -> None:
    resultados.append(ok)
    marca = "OK   " if ok else "FALHA"
    print(f"{marca} {numero}. {descricao}" + (f"  ({detalhe})" if detalhe else ""))


def contar(con: sqlite3.Connection, tabela: str) -> int:
    return con.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]


def palavra_dos_documentos(con: sqlite3.Connection) -> str | None:
    """Uma palavra comprida de um trecho de verdade: a pergunta tem que achar algo."""
    for (texto,) in con.execute("SELECT texto FROM trecho ORDER BY documento_id, ordem LIMIT 50"):
        candidatas = sorted((p for p in palavras(texto) if len(p) >= 7 and p.isalpha()), key=len, reverse=True)
        if candidatas:
            return candidatas[0]
    return None


def main() -> int:
    dados = Path(os.environ.get("CHATBOT_DADOS", "dados"))
    caminho_banco = str(dados / "chatbot.db")
    print(f"Validação da aula 8 · banco: {caminho_banco}\n")

    with TestClient(criar_app(caminho_banco=caminho_banco), raise_server_exceptions=False) as cliente:  # sobe o sistema: aplica as migrations
        with closing(sqlite3.connect(caminho_banco)) as con:
            versoes = [v for (v,) in con.execute("SELECT versao FROM migracao ORDER BY versao")]
            conferir(1, "Migrations 001 a 005 aplicadas (tabela migracao)", versoes[:5] == VERSOES, ", ".join(versoes))

            documentos = con.execute("SELECT COUNT(*) FROM documento WHERE situacao = 'disponivel'").fetchone()[0]
            trechos = contar(con, "trecho")
            conferir(2, "Documentos do grupo carregados", documentos > 0 and trechos > 0, f"{documentos} disponíveis, {trechos} trechos")
            palavra = palavra_dos_documentos(con)
            antes = {t: contar(con, t) for t in TABELAS}

        pagina = cliente.get("/").text
        tela_ok = bool(re.search(r"fetch\(\s*[\"'`]/sessoes", pagina)) and "A tela ainda não conversa" not in pagina
        conferir(3, "Tela de chat liga na API (TODOs 19 e 20)", tela_ok)

        r = cliente.post("/sessoes")
        sessao = r.json() if r.status_code == 201 else {}
        conferir(4, "POST /sessoes → 201 com a saudação (RF01)", r.status_code == 201 and bool(sessao.get("saudacao")), f"{r.status_code}: {sessao.get('saudacao', '')}")
        sessao_id = sessao.get("id")

        pergunta = f"{palavra}?"
        r = cliente.post(f"/sessoes/{sessao_id}/perguntas", json={"texto": pergunta})
        corpo = r.json() if r.status_code == 201 else {}
        citacoes = corpo.get("citacoes", [])
        conferir(5, "Pergunta sobre os documentos → resposta com citação (RF06, RF07)", r.status_code == 201 and len(citacoes) > 0, f'"{pergunta}"')
        for c in citacoes:
            print(f"        Fonte: {c}")
        sessao_id = corpo.get("sessao_id", sessao_id)

        r = cliente.post(f"/sessoes/{sessao_id}/perguntas", json={"texto": "xqzwk ykvbt"})
        corpo = r.json() if r.status_code == 201 else {}
        conferir(6, 'Pergunta sem resposta → "não encontrei", sem citação', r.status_code == 201 and "não encontrei" in corpo.get("resposta", "").lower() and corpo.get("citacoes") == [], corpo.get("resposta", str(r.status_code)))

        r = cliente.get(f"/sessoes/{sessao_id}")
        mensagens = r.json().get("mensagens", []) if r.status_code == 200 else []
        conferir(7, "GET /sessoes/{id} → as 2 perguntas, em ordem (RF10)", [m.get("pergunta") for m in mensagens][-2:] == [pergunta, "xqzwk ykvbt"], f"{len(mensagens)} mensagens")

        with closing(sqlite3.connect(caminho_banco)) as con:
            linhas = {t: contar(con, t) for t in TABELAS}
        novas = {t: linhas[t] - antes[t] for t in ["sessao", "pergunta", "resposta", "citacao"]}
        conferir(8, "Esta validação gravou no banco (RF09)", novas["sessao"] >= 1 and novas["pergunta"] == 2 and novas["resposta"] == 2 and novas["citacao"] >= 1, ", ".join(f"{t} +{n}" for t, n in novas.items()))

    certos = sum(resultados)
    print(f"\n{certos} de {len(resultados)} conferências OK.", "Tudo certo!" if certos == len(resultados) else "Veja as FALHAS acima.")
    return 0 if certos == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
