"""Citação da fonte (RF07): de onde veio cada parte da resposta."""

from app.pergunta.modelo import Citacao, TrechoEncontrado

# Quantos caracteres do trecho aparecem na citação.
LIMITE_RESUMO = 80


# AULA 8 — TODO 17 (Citar a fonte): a regra 5.
# Uma Citacao para cada trecho, na mesma ordem, com documento, título, ordem e texto.
# O mesmo trecho (mesmo documento e mesma ordem) aparece uma vez só.
# Nenhum trecho: lista vazia.
def citar(trechos: list[TrechoEncontrado]) -> list[Citacao]:
    citacoes = []
    vistos = set()

    for trecho in trechos:
        chave = (trecho.documento_id, trecho.ordem)
        if chave in vistos:
            continue
        vistos.add(chave)
        citacoes.append(
            Citacao(
                documento_id=trecho.documento_id,
                titulo=trecho.titulo,
                ordem=trecho.ordem,
                texto=trecho.texto,
            )
        )

    return citacoes


# AULA 8 — TODO 18 (Citar a fonte): como a citação aparece para o Usuário.
# Formato:  receitas.pdf, trecho 3: "começo do texto…"
# O começo do texto tem no máximo LIMITE_RESUMO caracteres e não corta palavra;
# se o texto foi cortado, termina com "…". Texto curto aparece inteiro, sem "…".
def formatar(citacao: Citacao) -> str:
    texto = citacao.texto

    if len(texto) > LIMITE_RESUMO:
        candidato = texto[:LIMITE_RESUMO].rstrip()
        if " " in candidato:
            candidato = candidato.rsplit(" ", 1)[0]
        texto = candidato.rstrip() + "…"

    return f'{citacao.titulo}, trecho {citacao.ordem}: "{texto}"'
