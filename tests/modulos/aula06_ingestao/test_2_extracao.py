"""TODO 3 (PDF) e TODO 4 (HTML): extrair o texto de cada arquivo.

ARQUIVO DO PROFESSOR: não altere.
"""

import pytest

from app.ingestao.extratores import ExtracaoError, ExtratorHTML, ExtratorPDF


# --- TODO 3 ------------------------------------------------------------------

def test_pdf_com_texto(arquivos):
    texto = ExtratorPDF().extrair(arquivos / "com_texto.pdf")
    assert "pressão recomendada" in texto
    assert "óleo do motor" in texto  # a segunda página também entra


def test_pdf_escaneado_nao_tem_texto(arquivos):
    with pytest.raises(ExtracaoError):
        ExtratorPDF().extrair(arquivos / "escaneado.pdf")


def test_pdf_corrompido(arquivos):
    with pytest.raises(ExtracaoError):
        ExtratorPDF().extrair(arquivos / "corrompido.pdf")


# --- TODO 4 ------------------------------------------------------------------

def test_html_traz_o_conteudo(arquivos):
    texto = ExtratorHTML().extrair(arquivos / "pagina.html")
    assert "sete cartas" in texto
    assert "descartar todas as cartas" in texto


def test_html_sem_script_estilo_menu_e_rodape(arquivos):
    texto = ExtratorHTML().extrair(arquivos / "pagina.html")
    for lixo in ["codigo-de-propaganda", "font-family", "Loja", "Copyright"]:
        assert lixo not in texto


def test_html_vazio(tmp_path):
    vazio = tmp_path / "vazio.html"
    vazio.write_text("<html><body><nav>menu</nav></body></html>", encoding="utf-8")
    with pytest.raises(ExtracaoError):
        ExtratorHTML().extrair(vazio)
