"""Relatório dos trechos de cada documento: onde olhar para conferir a importação.

PRONTO: não faz parte da atividade.

    py -m scripts.relatorio_trechos

Os números apontam para os 7 sinais do slide "Conferir a importação". O relatório
não decide nada sozinho: ele mostra onde abrir o trecho e comparar com o PDF.
"""

import os
import re
from collections import Counter
from pathlib import Path

from app.ingestao.repositorio import RepositorioDocumentosSQLite

# Sinal 1: palavra grudada na seguinte depois de um ponto ("libras.Troque").
GRUDADAS = re.compile(r"[a-zà-ú]\.[A-ZÀ-Ú][a-zà-ú]")
# Sinal 1: palavra partida por hífen invisível do PDF ("especia\xad rias") ou letras separadas ("O v o s").
HIFEN_INVISIVEL = "\u00ad"
LETRAS_SEPARADAS = re.compile(r"(?:\b\w ){3,}\w\b")
# Sinal 2: acentos trocados por símbolos ("Ã§", "Ã£", "Â").
CODIFICACAO = re.compile(r"[ÃÂ][\u0080-\u00bf]")


def main() -> None:
    dados = Path(os.environ.get("CHATBOT_DADOS", "dados"))
    repositorio = RepositorioDocumentosSQLite(str(dados / "chatbot.db"))
    documentos = repositorio.listar()
    if not documentos:
        print("Nenhum documento na base. Rode antes: py -m scripts.carregar_fontes")
        return

    for documento in documentos:
        print(f"\n#{documento.id} {documento.titulo}  [{documento.situacao.value}]")
        if documento.motivo_falha:
            print(f"   motivo da falha: {documento.motivo_falha}")
        trechos = [t.texto for t in documento.trechos]
        if not trechos:
            print("   sem trechos")
            continue
        tamanhos = [len(t) for t in trechos]
        print(f"   trechos: {len(trechos)}   tamanho mín/méd/máx: "
              f"{min(tamanhos)}/{sum(tamanhos) // len(tamanhos)}/{max(tamanhos)}")

        avisos = []
        grudadas = sum(len(GRUDADAS.findall(t)) for t in trechos)
        if grudadas:
            avisos.append(f"sinal 1: {grudadas} palavras grudadas depois de ponto")
        partidas = sum(t.count(HIFEN_INVISIVEL) for t in trechos)
        if partidas:
            avisos.append(f"sinal 1: {partidas} palavras partidas por hífen invisível (ex.: especia- rias)")
        separadas = sum(len(LETRAS_SEPARADAS.findall(t)) for t in trechos)
        if separadas:
            avisos.append(f"sinal 1: {separadas} palavras com letras separadas (ex.: O v o s)")
        codificacao = sum(len(CODIFICACAO.findall(t)) for t in trechos)
        if codificacao:
            avisos.append(f"sinal 2: {codificacao} acentos trocados por símbolos")
        inicios = Counter(" ".join(t.split()[:6]) for t in trechos)
        repetidos = sum(n for n in inicios.values() if n > 1)
        if repetidos:
            avisos.append(f"sinal 3: {repetidos} trechos começam igual (cabeçalho ou rodapé?)")
        curtos = sum(1 for n in tamanhos if n < 100)
        if curtos:
            avisos.append(f"sinal 5: {curtos} trechos com menos de 100 caracteres")
        for aviso in avisos:
            print(f"   ⚠ {aviso}")
        print(f"   primeiro trecho: {trechos[0][:90]!r}")
        print(f"   último trecho:   {trechos[-1][-90:]!r}")
    print("\nConfira no SQLite Viewer (tabela trecho) os documentos com ⚠, com o PDF ao lado.")
    print("Sinais 4, 6 e 7 (corte no meio da frase, final perdido, duas colunas) só aparecem lendo o trecho.")


if __name__ == "__main__":
    main()
