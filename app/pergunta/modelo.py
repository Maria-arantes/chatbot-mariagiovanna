"""Modelo da pergunta: a Sessão, os trechos encontrados e as citações."""

from dataclasses import dataclass, field
from datetime import datetime, timedelta

# RF18: depois de 30 minutos sem mensagens, a sessão está encerrada.
TEMPO_LIMITE = timedelta(minutes=30)

# RF01: o que o chatbot diz ao iniciar uma sessão. O grupo pode trocar o texto.
SAUDACAO = "Olá! Faça uma pergunta sobre os documentos do grupo."

# Regra 6: nenhum trecho encontrado.
NAO_ENCONTREI = "Não encontrei essa informação nos documentos."


class SessaoNaoEncontradaError(Exception):
    """Não existe sessão com esse id."""


@dataclass
class Sessao:
    id: int
    criada_em: datetime
    ultima_mensagem_em: datetime

    # AULA 8 — TODO 13 (Iniciar sessão): a regra do RF18.
    # True se a última mensagem foi há MAIS de TEMPO_LIMITE (30 min) em relação a "agora".
    # "agora" vem de fora (não use datetime.now() aqui): assim os testes controlam o relógio.
    def encerrada(self, agora: datetime) -> bool:
        return agora - self.ultima_mensagem_em > TEMPO_LIMITE


@dataclass
class TrechoEncontrado:
    """Um trecho de um documento disponível, como a busca o enxerga."""

    documento_id: int
    titulo: str
    ordem: int
    texto: str


@dataclass
class Citacao:
    """A fonte de uma resposta: de qual documento e de qual trecho ela veio (RF07)."""

    documento_id: int
    titulo: str
    ordem: int
    texto: str


@dataclass
class Mensagem:
    """Uma pergunta e a sua resposta, como aparecem no histórico (RF10)."""

    pergunta: str
    resposta: str
    citacoes: list[Citacao] = field(default_factory=list)


@dataclass
class RespostaPergunta:
    """O que o serviço devolve depois de responder."""

    sessao_id: int
    texto: str
    citacoes: list[Citacao] = field(default_factory=list)
