"""Migrations simples: aplica os scripts de migracoes/ que ainda não rodaram.

PRONTO: não faz parte da atividade.

Cada script SQL tem um número (001_base.sql, 002_sessao.sql, ...). A tabela
de controle "migracao" guarda quais já foram aplicados neste banco. Ao subir o
sistema, só os scripts novos rodam, em ordem: os dados que já estão no banco
(os documentos da aula 6) não se perdem.

Regra: script aplicado nunca é editado. Precisa mudar uma tabela? Script novo.
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

PASTA_MIGRACOES = Path(__file__).parent.parent / "migracoes"

CONTROLE = """
CREATE TABLE IF NOT EXISTS migracao (
    versao TEXT PRIMARY KEY,
    aplicada_em TEXT NOT NULL
)
"""


def aplicar_migracoes(caminho_banco: str, pasta: Path = PASTA_MIGRACOES) -> list[str]:
    """Aplica os scripts ainda não registrados e devolve as versões aplicadas agora."""
    Path(caminho_banco).parent.mkdir(parents=True, exist_ok=True)
    aplicadas: list[str] = []
    with closing(sqlite3.connect(caminho_banco)) as con:
        con.execute(CONTROLE)
        ja_aplicadas = {linha[0] for linha in con.execute("SELECT versao FROM migracao")}
        for script in sorted(pasta.glob("*.sql")):
            versao = script.stem
            if versao in ja_aplicadas:
                continue
            con.executescript(script.read_text(encoding="utf-8"))
            con.execute(
                "INSERT INTO migracao (versao, aplicada_em) VALUES (?, ?)",
                (versao, datetime.now().isoformat()),
            )
            con.commit()
            aplicadas.append(versao)
    return aplicadas
