"""Extratores de texto: um para cada tipo de arquivo, com a mesma interface.

É o Strategy da aula 3: o serviço escolhe o extrator pelo tipo do documento e
chama extrair() sem saber qual é.
"""

from pathlib import Path
from typing import Protocol

from bs4 import BeautifulSoup
from pypdf import PdfReader


class ExtracaoError(Exception):
    """O arquivo não tem texto aproveitável. A mensagem vira o motivo da falha."""


class Extrator(Protocol):
    def extrair(self, caminho: Path) -> str: ...


class ExtratorPDF:
    # TODO 3 — devolver o texto de todas as páginas do PDF (pypdf: PdfReader).
    # Por quê: é daqui que sai o texto que o assistente vai consultar.
    # PDF que não abre: raise ExtracaoError com o motivo (use "from erro").
    # PDF sem texto (escaneado ou vazio): raise ExtracaoError("PDF sem texto ...").
    def extrair(self, caminho: Path) -> str:
        raise NotImplementedError("TODO 3")


class ExtratorHTML:
    # Partes da página que não são conteúdo.
    FORA_DO_CONTEUDO = ["script", "style", "nav", "footer"]

    # TODO 4 — devolver só o texto do conteúdo da página (BeautifulSoup, "html.parser").
    # Por quê: menu, rodapé e scripts virariam trechos inúteis na busca.
    # Remova as marcas de FORA_DO_CONTEUDO antes de pegar o texto.
    # Página sem texto: raise ExtracaoError.
    def extrair(self, caminho: Path) -> str:
        raise NotImplementedError("TODO 4")
