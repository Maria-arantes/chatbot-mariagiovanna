"""Serviço de pergunta: o caminho de uma pergunta até a resposta com citação.

É este caminho que o diagrama de sequência da aula 8 desenha.
"""

from datetime import datetime

from app.pergunta import citacao
from app.pergunta.busca import Buscador
from app.pergunta.modelo import NAO_ENCONTREI, RespostaPergunta, SessaoNaoEncontradaError
from app.pergunta.repositorio import RepositorioConversaSQLite


class ServicoPergunta:
    def __init__(self, repositorio: RepositorioConversaSQLite, buscador: Buscador):
        self.repositorio = repositorio
        self.buscador = buscador

    # AULA 8 — TODO 16 (Fazer pergunta): regras 2, 3, 6 e 9.
    # 1. agora = agora ou datetime.now()
    # 2. busque a sessão no repositório; não existe: raise SessaoNaoEncontradaError
    # 3. sessão encerrada (sessao.encerrada(agora)): crie outra com repositorio.criar_sessao(agora)
    #    e use a nova daqui em diante (RF18)
    # 4. trechos = self.buscador.buscar(texto)
    # 5. nenhum trecho: resposta NAO_ENCONTREI e nenhuma citação;
    #    senão: "Encontrei nos documentos:" + o texto de cada trecho (um por linha)
    #    e as citações com citacao.citar(trechos)
    # 6. grave tudo com repositorio.registrar(...) e devolva RespostaPergunta
    def perguntar(self, sessao_id: int, texto: str, agora: datetime | None = None) -> RespostaPergunta:
        momento = agora or datetime.now()
        sessao = self.repositorio.buscar_sessao(sessao_id)
        if sessao is None:
            raise SessaoNaoEncontradaError(f"sessão {sessao_id} não existe")

        if sessao.encerrada(momento):
            sessao = self.repositorio.criar_sessao(momento)

        trechos = self.buscador.buscar(texto)
        if not trechos:
            resposta_texto = NAO_ENCONTREI
            citacoes = []
        else:
            resposta_texto = "Encontrei nos documentos:\n" + "\n".join(
                trecho.texto for trecho in trechos
            )
            citacoes = citacao.citar(trechos)

        self.repositorio.registrar(
            sessao.id,
            texto,
            resposta_texto,
            citacoes,
            momento,
        )
        return RespostaPergunta(
            sessao_id=sessao.id,
            texto=resposta_texto,
            citacoes=citacoes,
        )
