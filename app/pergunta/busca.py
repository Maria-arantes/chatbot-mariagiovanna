"""Busca por palavra-chave nos trechos (RF06, parcial: a busca vetorial vem na aula 11).

É um Strategy, como os extratores da aula 6: o serviço de pergunta recebe um
buscador e chama buscar() sem saber como ele busca. Na aula 11 entra outro
buscador (vetorial) com a mesma interface, sem mexer no serviço.
"""

import re
from typing import Protocol

from app.pergunta.modelo import TrechoEncontrado

# Palavras que aparecem em quase toda pergunta e não ajudam a achar o trecho.
# DECISÃO DO GRUPO: quais palavras ficam aqui? Justifique com um teste em tests/grupo/.
PALAVRAS_IGNORADAS = {
    "a", "o", "as", "os", "um", "uma", "de", "da", "do", "das", "dos",
    "e", "é", "em", "no", "na", "nos", "nas", "que", "para", "por", "com",
}


def palavras(texto: str) -> set[str]:
    """As palavras de um texto, em minúsculas, sem pontuação e sem as ignoradas. PRONTO."""
    return {p for p in re.findall(r"\w+", texto.lower()) if p not in PALAVRAS_IGNORADAS}


class FonteDeTrechos(Protocol):
    def trechos_disponiveis(self) -> list[TrechoEncontrado]: ...


class Buscador(Protocol):
    def buscar(self, pergunta: str, k: int = 3) -> list[TrechoEncontrado]: ...


class BuscaPalavraChave:
    def __init__(self, fonte: FonteDeTrechos):
        self.fonte = fonte

    # AULA 8 — TODO 15 (Fazer pergunta): a regra 4.
    # Devolve no máximo k trechos que têm pelo menos uma palavra da pergunta
    # (use palavras() nos dois lados). Primeiro, os que têm MAIS palavras em comum;
    # empate: na ordem em que vieram da fonte. Nenhum em comum: lista vazia.
    def buscar(self, pergunta: str, k: int = 3) -> list[TrechoEncontrado]:
        if k <= 0:
            return []

        palavras_pergunta = palavras(pergunta)
        encontrados = []

        for trecho in self.fonte.trechos_disponiveis():
            quantidade = len(palavras_pergunta & palavras(trecho.texto))
            if quantidade:
                encontrados.append((quantidade, trecho))

        encontrados.sort(key=lambda item: -item[0])
        return [trecho for _, trecho in encontrados[:k]]
