"""Carrega de uma vez todos os documentos de docs/fontes/ (o mesmo caminho do POST /documentos).

PRONTO: não faz parte da atividade.

    py -m scripts.carregar_fontes               envia só os que ainda não estão na base
    py -m scripts.carregar_fontes --recarregar  remove todos e envia de novo

Usa o banco de dados/ (ou o de CHATBOT_DADOS), o mesmo da aplicação.
"""

import argparse
import os
from pathlib import Path

from app.ingestao.repositorio import RepositorioDocumentosSQLite
from app.ingestao.servico import TIPOS, ServicoIngestao
from app.migracoes import aplicar_migracoes


def main() -> None:
    argumentos = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argumentos.add_argument("--pasta", default="docs/fontes", help="pasta com os PDFs e HTMLs do grupo")
    argumentos.add_argument("--recarregar", action="store_true", help="remove todos os documentos e envia de novo")
    opcoes = argumentos.parse_args()

    dados = Path(os.environ.get("CHATBOT_DADOS", "dados"))
    caminho_banco = str(dados / "chatbot.db")
    novas = aplicar_migracoes(caminho_banco)
    if novas:
        print(f"Migrations aplicadas: {', '.join(novas)}")

    servico = ServicoIngestao(RepositorioDocumentosSQLite(caminho_banco), dados / "documentos")
    existentes = {d.titulo: d for d in servico.listar()}
    if opcoes.recarregar:
        for documento in existentes.values():
            servico.repositorio.remover(documento.id)
        existentes = {}

    arquivos = sorted(p for p in Path(opcoes.pasta).iterdir() if p.suffix.lower() in TIPOS)
    if not arquivos:
        print(f"Nenhum PDF ou HTML em {opcoes.pasta}/")
    for arquivo in arquivos:
        if arquivo.name in existentes:
            print(f"já está na base   {arquivo.name}")
            continue
        documento = servico.enviar(arquivo.name, arquivo.read_bytes())
        detalhe = f"{len(documento.trechos)} trechos" if documento.motivo_falha is None else documento.motivo_falha
        print(f"{documento.situacao.value:<11} {arquivo.name}  ({detalhe})")


if __name__ == "__main__":
    main()
