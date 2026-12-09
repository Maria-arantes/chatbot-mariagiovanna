from app.ingestao.extratores import ExtracaoError
from app.ingestao.modelo import Documento, Situacao
from app.ingestao.servico import ServicoIngestao


class RepositorioFalso:
    def __init__(self):
        self.documento = None

    def atualizar(self, documento):
        self.documento = documento


class ExtratorFalso:
    def __init__(self, texto=None, erro=None):
        self.texto = texto
        self.erro = erro

    def extrair(self, caminho):
        if self.erro:
            raise self.erro
        return self.texto


def test_processar_disponibiliza_documento_e_guarda_trechos(tmp_path):
    repositorio = RepositorioFalso()
    servico = ServicoIngestao(repositorio, tmp_path)
    servico.extratores["html"] = ExtratorFalso(texto="primeiro segundo")
    documento = Documento("teste.html", "html", str(tmp_path / "teste.html"))

    servico.processar(documento)

    assert documento.situacao == Situacao.DISPONIVEL
    assert [trecho.ordem for trecho in documento.trechos] == [1]
    assert documento.trechos[0].texto == "primeiro segundo"
    assert repositorio.documento is documento


def test_processar_registra_falha_e_atualiza_documento(tmp_path):
    repositorio = RepositorioFalso()
    servico = ServicoIngestao(repositorio, tmp_path)
    servico.extratores["pdf"] = ExtratorFalso(
        erro=ExtracaoError("PDF sem texto aproveitável")
    )
    documento = Documento("teste.pdf", "pdf", str(tmp_path / "teste.pdf"))

    servico.processar(documento)

    assert documento.situacao == Situacao.FALHA
    assert documento.motivo_falha == "PDF sem texto aproveitável"
    assert repositorio.documento is documento
