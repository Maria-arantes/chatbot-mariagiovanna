"""Serviço da sessão (RF01, RF10). PRONTO: as rotas da sessão são o TODO 14."""

from datetime import datetime

from app.pergunta.modelo import Mensagem, Sessao, SessaoNaoEncontradaError
from app.pergunta.repositorio import RepositorioConversaSQLite


class ServicoSessao:
    def __init__(self, repositorio: RepositorioConversaSQLite):
        self.repositorio = repositorio

    def iniciar(self, agora: datetime | None = None) -> Sessao:
        return self.repositorio.criar_sessao(agora or datetime.now())

    def historico(self, id: int) -> list[Mensagem]:
        if self.repositorio.buscar_sessao(id) is None:
            raise SessaoNaoEncontradaError(f"sessão {id} não existe")
        return self.repositorio.historico(id)
