"""Aula 8 — Fazer pergunta [RF06, RF09]: TODOs 15 e 16.

ARQUIVO DO PROFESSOR: não altere.

Estes testes não dependem dos TODOs das outras pessoas: a regra dos 30 minutos
(TODO 13) e a citação (TODOs 17 e 18) são trocadas por dublês com monkeypatch.
"""

from datetime import datetime

import pytest

from app.pergunta import citacao
from app.pergunta.busca import BuscaPalavraChave
from app.pergunta.modelo import NAO_ENCONTREI, Citacao, Sessao

AGORA = datetime(2026, 12, 16, 20, 0, 0)

# --- TODO 15: a busca ---------------------------------------------------------


def test_busca_devolve_os_trechos_com_palavras_da_pergunta(fonte_falsa):
    busca = BuscaPalavraChave(fonte_falsa(["Asse o bolo por 40 minutos.", "Lave o arroz antes."]))

    encontrados = busca.buscar("Quanto tempo de forno para o bolo?")

    assert [t.texto for t in encontrados] == ["Asse o bolo por 40 minutos."]


def test_busca_poe_primeiro_o_trecho_com_mais_palavras_em_comum(fonte_falsa):
    busca = BuscaPalavraChave(
        fonte_falsa(["Bolo de fubá simples.", "Bolo de cenoura com cobertura de chocolate."])
    )

    encontrados = busca.buscar("bolo de cenoura com chocolate")

    assert [t.ordem for t in encontrados] == [2, 1]


def test_busca_ignora_maiusculas_e_pontuacao(fonte_falsa):
    busca = BuscaPalavraChave(fonte_falsa(["A pressão é de 32 libras.Troque o óleo a cada 10 mil km."]))

    assert len(busca.buscar("TROQUE O ÓLEO")) == 1


def test_busca_sem_palavra_em_comum_devolve_lista_vazia(fonte_falsa):
    busca = BuscaPalavraChave(fonte_falsa(["Asse o bolo por 40 minutos."]))

    assert busca.buscar("futebol") == []


def test_busca_devolve_no_maximo_k_trechos(fonte_falsa):
    busca = BuscaPalavraChave(fonte_falsa([f"receita de bolo {n}" for n in range(10)]))

    assert len(busca.buscar("bolo", k=3)) == 3


# --- TODO 16: perguntar ------------------------------------------------------


@pytest.fixture
def dubles(monkeypatch):
    """Troca a regra dos 30 min e a citação por dublês. Devolve um dicionário para ajustar."""
    estado = {"encerrada": False}
    monkeypatch.setattr(Sessao, "encerrada", lambda self, agora: estado["encerrada"])
    monkeypatch.setattr(
        citacao, "citar", lambda trechos: [Citacao(t.documento_id, t.titulo, t.ordem, t.texto) for t in trechos]
    )
    monkeypatch.setattr(citacao, "formatar", lambda c: f"fonte {c.ordem}")
    return estado


def test_perguntar_responde_com_os_trechos_e_grava(cliente, enviar, repositorio, dubles):
    enviar("com_texto.pdf")  # "Manual do carro. A pressão recomendada dos pneus é de 32 libras..."
    sessao = repositorio.criar_sessao(AGORA)

    r = cliente.post(f"/sessoes/{sessao.id}/perguntas", json={"texto": "Qual a pressão dos pneus?"})

    assert r.status_code == 201
    assert r.json()["sessao_id"] == sessao.id
    assert "32 libras" in r.json()["resposta"]
    assert r.json()["citacoes"] == ["fonte 1"]
    assert [m.pergunta for m in repositorio.historico(sessao.id)] == ["Qual a pressão dos pneus?"]


def test_pergunta_sem_trecho_responde_que_nao_encontrou(cliente, enviar, repositorio, dubles):
    enviar("com_texto.pdf")
    sessao = repositorio.criar_sessao(AGORA)

    r = cliente.post(f"/sessoes/{sessao.id}/perguntas", json={"texto": "Quem ganhou a copa?"})

    assert r.status_code == 201
    assert r.json()["resposta"] == NAO_ENCONTREI
    assert r.json()["citacoes"] == []


def test_sessao_encerrada_abre_outra_sessao(cliente, enviar, repositorio, dubles):
    enviar("com_texto.pdf")
    antiga = repositorio.criar_sessao(AGORA)
    dubles["encerrada"] = True

    r = cliente.post(f"/sessoes/{antiga.id}/perguntas", json={"texto": "Qual a pressão dos pneus?"})

    nova = r.json()["sessao_id"]
    assert nova != antiga.id
    assert repositorio.historico(antiga.id) == []
    assert len(repositorio.historico(nova)) == 1


def test_pergunta_em_sessao_inexistente_da_404(cliente, dubles):
    r = cliente.post("/sessoes/999/perguntas", json={"texto": "Qual a pressão dos pneus?"})

    assert r.status_code == 404
