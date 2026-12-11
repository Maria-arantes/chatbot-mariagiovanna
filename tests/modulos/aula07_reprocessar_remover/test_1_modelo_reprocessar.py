"""Reprocessar documento com falha [RF16], parte do modelo: aluno 1 (TODOs 7 e 8).

Regras 1 a 4 do slide "O que o código precisa respeitar".
Onde: modelo.py (pode_reprocessar, reenviar).
ARQUIVO DO PROFESSOR: não altere.
"""

from datetime import datetime

import pytest

from app.ingestao.modelo import Documento, Situacao, Tentativa, TransicaoInvalidaError


def em_falha(falhas: int) -> Documento:
    """Documento em FALHA depois de `falhas` tentativas com falha."""
    tentativas = [Tentativa(datetime.now(), "falha", f"motivo {i + 1}") for i in range(falhas)]
    return Documento(titulo="escaneado.pdf", tipo="pdf", situacao=Situacao.FALHA, tentativas=tentativas)


# --- modelo.py: a guarda [tentativas com falha < 3] e a seta reprocessar ------

def test_pode_reprocessar_com_menos_de_3_falhas():
    assert em_falha(1).pode_reprocessar() is True
    assert em_falha(2).pode_reprocessar() is True


def test_nao_pode_reprocessar_com_3_falhas():  # regra 3
    assert em_falha(3).pode_reprocessar() is False


def test_nao_pode_reprocessar_documento_disponivel():  # regra 1
    doc = Documento(titulo="manual.pdf", tipo="pdf", situacao=Situacao.DISPONIVEL,
                    tentativas=[Tentativa(datetime.now(), "sucesso")])
    assert doc.pode_reprocessar() is False
    with pytest.raises(TransicaoInvalidaError):
        doc.reenviar()


def test_reenviar_volta_para_enviado_e_guarda_as_falhas():  # regras 2 e 4
    doc = em_falha(1)
    doc.reenviar()
    assert doc.situacao == Situacao.ENVIADO
    assert len(doc.tentativas) == 1
    assert doc.tentativas[0].motivo_falha == "motivo 1"
