"""Reprocessar documento com falha [RF16], serviço e rota: aluno 2 (TODOs 9 e 10).

Regras 1 a 3, pela API. Onde: servico.py (reprocessar) e rotas.py (POST /documentos/{id}/reprocessar).
Estes testes também precisam do modelo.py do aluno 1 (TODOs 7 e 8): git pull depois do push dele.
ARQUIVO DO PROFESSOR: não altere.
"""


# --- servico.py e rotas.py: POST /documentos/{id}/reprocessar -----------------

def test_reprocessar_pela_api_abre_nova_tentativa(enviar, cliente):
    doc = enviar("escaneado.pdf")  # PDF só com imagem: falha de novo, mas conta
    r = cliente.post(f"/documentos/{doc['id']}/reprocessar")
    assert r.status_code == 200
    assert r.json()["tentativas"] == 2
    assert r.json()["situacao"] == "falha"
    assert r.json()["motivo_falha"]


def test_reprocessar_na_quarta_vez_e_recusado(enviar, cliente):  # regra 3
    doc = enviar("escaneado.pdf")
    assert cliente.post(f"/documentos/{doc['id']}/reprocessar").status_code == 200
    assert cliente.post(f"/documentos/{doc['id']}/reprocessar").status_code == 200
    r = cliente.post(f"/documentos/{doc['id']}/reprocessar")
    assert r.status_code == 409
    assert cliente.get("/documentos").json()[0]["tentativas"] == 3


def test_reprocessar_documento_disponivel_e_recusado(enviar, cliente):  # regra 1
    doc = enviar("com_texto.pdf")
    r = cliente.post(f"/documentos/{doc['id']}/reprocessar")
    assert r.status_code == 409
