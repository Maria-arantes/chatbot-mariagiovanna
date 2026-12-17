"""Aula 8 — Iniciar sessão [RF01, RF10, RF18]: TODOs 13 e 14.

ARQUIVO DO PROFESSOR: não altere.
"""

from datetime import datetime, timedelta

from app.pergunta.modelo import SAUDACAO, Sessao

AGORA = datetime(2026, 12, 16, 20, 0, 0)


def test_sessao_com_mensagem_ha_29_minutos_continua_aberta():
    sessao = Sessao(id=1, criada_em=AGORA, ultima_mensagem_em=AGORA)

    assert sessao.encerrada(AGORA + timedelta(minutes=29)) is False


def test_sessao_sem_mensagem_ha_31_minutos_esta_encerrada():
    sessao = Sessao(id=1, criada_em=AGORA, ultima_mensagem_em=AGORA)

    assert sessao.encerrada(AGORA + timedelta(minutes=31)) is True


def test_iniciar_sessao_devolve_201_e_a_saudacao(cliente):
    r = cliente.post("/sessoes")

    assert r.status_code == 201
    assert isinstance(r.json()["id"], int)
    assert r.json()["saudacao"] == SAUDACAO


def test_sessao_nova_tem_historico_vazio(cliente):
    id = cliente.post("/sessoes").json()["id"]

    r = cliente.get(f"/sessoes/{id}")

    assert r.status_code == 200
    assert r.json() == {"id": id, "mensagens": []}


def test_historico_traz_perguntas_e_respostas_em_ordem(cliente, repositorio):
    id = cliente.post("/sessoes").json()["id"]
    repositorio.registrar(id, "Primeira?", "Resposta 1.", [], AGORA)
    repositorio.registrar(id, "Segunda?", "Resposta 2.", [], AGORA + timedelta(minutes=1))

    mensagens = cliente.get(f"/sessoes/{id}").json()["mensagens"]

    assert [m["pergunta"] for m in mensagens] == ["Primeira?", "Segunda?"]
    assert [m["resposta"] for m in mensagens] == ["Resposta 1.", "Resposta 2."]


def test_sessao_inexistente_da_404(cliente):
    assert cliente.get("/sessoes/999").status_code == 404
