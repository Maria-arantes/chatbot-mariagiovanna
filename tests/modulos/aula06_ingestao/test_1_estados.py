"""TODO 1 e TODO 2: as setas do diagrama de estados no Documento.

ARQUIVO DO PROFESSOR: não altere.
"""

import pytest

from app.ingestao.modelo import Documento, Situacao, TransicaoInvalidaError


def novo() -> Documento:
    return Documento(titulo="manual.pdf", tipo="pdf")


def ate_disponivel(doc: Documento) -> None:
    doc.iniciar()
    doc.avancar(Situacao.FRAGMENTANDO)
    doc.avancar(Situacao.GERANDO_EMBEDDINGS)
    doc.avancar(Situacao.DISPONIVEL)


def ate_falha(doc: Documento) -> None:
    doc.iniciar()
    doc.falhar("PDF sem texto")


# --- TODO 1: caminho feliz ---------------------------------------------------

def test_documento_novo_esta_enviado_e_sem_tentativas():
    doc = novo()
    assert doc.situacao == Situacao.ENVIADO
    assert doc.tentativas == []


def test_iniciar_vai_para_extraindo_texto_e_conta_uma_tentativa():
    doc = novo()
    doc.iniciar()
    assert doc.situacao == Situacao.EXTRAINDO_TEXTO
    assert len(doc.tentativas) == 1


def test_caminho_feliz_chega_a_disponivel_com_sucesso():
    doc = novo()
    ate_disponivel(doc)
    assert doc.situacao == Situacao.DISPONIVEL
    assert doc.tentativas[-1].resultado == "sucesso"


def test_nao_pula_etapa():
    doc = novo()
    doc.iniciar()
    with pytest.raises(TransicaoInvalidaError):
        doc.avancar(Situacao.DISPONIVEL)


def test_nao_inicia_duas_vezes():
    doc = novo()
    doc.iniciar()
    with pytest.raises(TransicaoInvalidaError):
        doc.iniciar()


# --- TODO 2: falha ----------------------------------------------------------

@pytest.mark.parametrize("etapas", [0, 1, 2])
def test_falha_a_partir_de_cada_etapa_guarda_o_motivo(etapas):
    doc = novo()
    doc.iniciar()
    for nova in [Situacao.FRAGMENTANDO, Situacao.GERANDO_EMBEDDINGS][:etapas]:
        doc.avancar(nova)
    doc.falhar("erro de teste")
    assert doc.situacao == Situacao.FALHA
    assert doc.tentativas[-1].resultado == "falha"
    assert doc.motivo_falha == "erro de teste"


def test_documento_disponivel_nao_falha():
    doc = novo()
    ate_disponivel(doc)
    with pytest.raises(TransicaoInvalidaError):
        doc.falhar("erro")
