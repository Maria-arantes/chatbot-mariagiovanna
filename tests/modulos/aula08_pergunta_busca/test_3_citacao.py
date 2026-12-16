"""Aula 8 — Citar a fonte [RF07]: TODOs 17 e 18.

ARQUIVO DO PROFESSOR: não altere.
"""

from app.pergunta.citacao import LIMITE_RESUMO, citar, formatar
from app.pergunta.modelo import Citacao, TrechoEncontrado


def _trecho(ordem: int, texto: str = "texto", documento_id: int = 1) -> TrechoEncontrado:
    return TrechoEncontrado(documento_id=documento_id, titulo="receitas.pdf", ordem=ordem, texto=texto)


def test_citar_cria_uma_citacao_por_trecho_na_mesma_ordem():
    citacoes = citar([_trecho(3, "bolo"), _trecho(1, "arroz")])

    assert citacoes == [
        Citacao(documento_id=1, titulo="receitas.pdf", ordem=3, texto="bolo"),
        Citacao(documento_id=1, titulo="receitas.pdf", ordem=1, texto="arroz"),
    ]


def test_citar_nao_repete_o_mesmo_trecho():
    citacoes = citar([_trecho(2), _trecho(2), _trecho(2, documento_id=5)])

    assert [(c.documento_id, c.ordem) for c in citacoes] == [(1, 2), (5, 2)]


def test_citar_sem_trechos_devolve_lista_vazia():
    assert citar([]) == []


def test_formatar_mostra_documento_trecho_e_texto_curto_inteiro():
    citacao = Citacao(documento_id=1, titulo="receitas.pdf", ordem=3, texto="Asse por 40 minutos.")

    assert formatar(citacao) == 'receitas.pdf, trecho 3: "Asse por 40 minutos."'


def test_formatar_corta_texto_longo_sem_cortar_palavra():
    texto = "palavra " * 30  # 240 caracteres
    citacao = Citacao(documento_id=1, titulo="receitas.pdf", ordem=1, texto=texto)

    resultado = formatar(citacao)
    resumo = resultado.split(': "', 1)[1].rstrip('"')

    assert resumo.endswith("…")
    assert len(resumo) <= LIMITE_RESUMO + 1
    assert all(p == "palavra" for p in resumo.rstrip("…").split())
