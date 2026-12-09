"""Fragmentador: corta o texto em trechos para a busca das aulas 8 e 11.

PRONTO: não faz parte da atividade da aula 6.
"""


class Fragmentador:
    def __init__(self, tamanho_maximo: int = 1000):
        self.tamanho_maximo = tamanho_maximo

    def fragmentar(self, texto: str) -> list[str]:
        """Trechos de até tamanho_maximo caracteres, sem cortar palavra, na ordem."""
        trechos: list[str] = []
        atual = ""
        for palavra in texto.split():
            candidato = f"{atual} {palavra}" if atual else palavra
            if len(candidato) <= self.tamanho_maximo:
                atual = candidato
            else:
                trechos.append(atual)
                atual = palavra
        if atual:
            trechos.append(atual)
        return trechos
