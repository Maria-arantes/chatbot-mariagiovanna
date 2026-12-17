"""Rotas da sessão e da pergunta: recebem o pedido, chamam o serviço e devolvem o código HTTP.

A rota não fala com o banco nem com a busca: só com o serviço.
"""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.pergunta import citacao
from app.pergunta.busca import BuscaPalavraChave
from app.pergunta.modelo import SAUDACAO, Mensagem, SessaoNaoEncontradaError
from app.pergunta.repositorio import RepositorioConversaSQLite
from app.pergunta.servico_pergunta import ServicoPergunta
from app.pergunta.servico_sessao import ServicoSessao

rotas = APIRouter(prefix="/sessoes", tags=["sessões e perguntas"])


# PRONTO: monta os serviços com o banco da aplicação.
def repositorio(request: Request) -> RepositorioConversaSQLite:
    return RepositorioConversaSQLite(request.app.state.caminho_banco)


def servico_sessao(request: Request) -> ServicoSessao:
    return ServicoSessao(repositorio(request))


def servico_pergunta(request: Request) -> ServicoPergunta:
    repo = repositorio(request)
    return ServicoPergunta(repo, BuscaPalavraChave(repo))


# PRONTO: o JSON de uma mensagem do histórico.
def mensagem_json(mensagem: Mensagem) -> dict:
    return {
        "pergunta": mensagem.pergunta,
        "resposta": mensagem.resposta,
        "citacoes": [citacao.formatar(c) for c in mensagem.citacoes],
    }


class PerguntaEntrada(BaseModel):
    texto: str = Field(min_length=1)


# AULA 8 — Iniciar sessão — TODO 14: as duas rotas da sessão (RF01, RF10).
# POST /sessoes: servico_sessao(request).iniciar(); devolve {"id": ..., "saudacao": SAUDACAO} com 201.
# GET /sessoes/{id}: devolve {"id": id, "mensagens": [mensagem_json(m) ...]} com o histórico;
#   SessaoNaoEncontradaError vira HTTPException 404.
@rotas.post("", status_code=201)
def iniciar_sessao(request: Request):
    sessao = servico_sessao(request).iniciar()
    return {"id": sessao.id, "saudacao": SAUDACAO}


@rotas.get("/{id}")
def ver_sessao(request: Request, id: int):
    try:
        mensagens = servico_sessao(request).historico(id)
    except SessaoNaoEncontradaError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    return {"id": id, "mensagens": [mensagem_json(m) for m in mensagens]}


# AULA 8 — Fazer pergunta — PRONTO: a rota chama o TODO 16 (servico_pergunta.py).
# POST /sessoes/{id}/perguntas  {"texto": "..."} → 201; sessão inexistente → 404; texto vazio → 422.
@rotas.post("/{id}/perguntas", status_code=201)
def fazer_pergunta(request: Request, id: int, entrada: PerguntaEntrada):
    try:
        resposta = servico_pergunta(request).perguntar(id, entrada.texto)
    except SessaoNaoEncontradaError as erro:
        raise HTTPException(status_code=404, detail=str(erro)) from erro
    return {
        "sessao_id": resposta.sessao_id,
        "resposta": resposta.texto,
        "citacoes": [citacao.formatar(c) for c in resposta.citacoes],
    }
