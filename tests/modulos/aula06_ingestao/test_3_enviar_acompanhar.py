"""TODO 5 (processar no serviço) e TODO 6 (rotas POST e GET).

User stories "Enviar documento" e "Acompanhar situação dos documentos".
ARQUIVO DO PROFESSOR: não altere.
"""


def test_pdf_com_texto_fica_disponivel(enviar):
    r = enviar("com_texto.pdf")
    assert r.status_code == 201
    doc = r.json()
    assert doc["situacao"] == "disponivel"
    assert doc["tentativas"] == 1
    assert doc["motivo_falha"] is None
    assert doc["trechos"] >= 1


def test_pdf_longo_vira_varios_trechos(enviar):
    doc = enviar("longo.pdf").json()
    assert doc["situacao"] == "disponivel"
    assert doc["trechos"] >= 5


def test_html_fica_disponivel(enviar):
    doc = enviar("pagina.html").json()
    assert doc["tipo"] == "html"
    assert doc["situacao"] == "disponivel"


def test_pdf_escaneado_fica_em_falha_com_motivo(enviar):
    r = enviar("escaneado.pdf")
    assert r.status_code == 201  # não é erro HTTP: o documento existe, em falha
    doc = r.json()
    assert doc["situacao"] == "falha"
    assert doc["motivo_falha"]
    assert doc["trechos"] == 0


def test_pdf_corrompido_fica_em_falha(enviar):
    doc = enviar("corrompido.pdf").json()
    assert doc["situacao"] == "falha"
    assert doc["motivo_falha"]


def test_docx_e_recusado_e_nada_e_criado(enviar, cliente):
    r = enviar("exemplo.docx")
    assert r.status_code == 415
    assert cliente.get("/documentos").json() == []


def test_arquivo_original_fica_na_pasta_de_dados(enviar, pasta_dados):
    enviar("com_texto.pdf")
    assert len(list(pasta_dados.iterdir())) == 1


def test_lista_mostra_a_situacao_de_cada_documento(enviar, cliente):
    enviar("com_texto.pdf")
    enviar("escaneado.pdf")
    r = cliente.get("/documentos")
    assert r.status_code == 200
    situacoes = {d["titulo"]: d["situacao"] for d in r.json()}
    assert situacoes == {"com_texto.pdf": "disponivel", "escaneado.pdf": "falha"}


def test_documentos_ficam_gravados_no_banco(enviar, caminho_banco, pasta_dados):
    # Outra aplicação com o mesmo banco enxerga o documento: está no SQLite, não na memória.
    from fastapi.testclient import TestClient

    from app.main import criar_app

    assert enviar("com_texto.pdf").status_code == 201
    with TestClient(criar_app(caminho_banco=caminho_banco, pasta_dados=str(pasta_dados))) as outro:
        r = outro.get("/documentos")
        assert r.status_code == 200
        assert len(r.json()) == 1
