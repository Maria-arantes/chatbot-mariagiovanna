"""Confere se os testes do professor (tests/modulos/) estão iguais aos do zip da aula.

No CI (automático):            python .github/conferir_testes.py
Professor, ao montar o zip:    python .github/conferir_testes.py gerar
"""
import hashlib
import sys
from pathlib import Path

PASTA = Path("tests/modulos")
LISTA = PASTA / "SHA256SUMS"


def resumo(arquivo: Path) -> str:
    # Ignora a diferença de fim de linha entre Windows (CRLF) e Linux (LF).
    conteudo = arquivo.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(conteudo).hexdigest()


def gerar() -> int:
    arquivos = sorted(p for p in PASTA.rglob("*.py") if "__pycache__" not in p.parts)
    linhas = [f"{resumo(p)}  {p.as_posix()}" for p in arquivos]
    LISTA.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"{len(linhas)} arquivos registrados em {LISTA}")
    return 0


def conferir() -> int:
    if not LISTA.exists():
        print(f"::warning::{LISTA} não encontrado: conferência dos testes do professor desligada.")
        return 0
    total = erros = 0
    for linha in LISTA.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        esperado, caminho = linha.split(maxsplit=1)
        arquivo = Path(caminho)
        total += 1
        if not arquivo.exists():
            print(f"::error file={caminho}::Teste do professor apagado: {caminho}. Copie de novo do zip da aula.")
            erros += 1
        elif resumo(arquivo) != esperado:
            print(f"::error file={caminho}::Teste do professor alterado: {caminho}. Copie de novo do zip da aula.")
            erros += 1
    if erros:
        print(f"{erros} de {total} arquivos de teste diferentes do zip do professor.")
        return 1
    print(f"OK: {total} arquivos de teste iguais aos do zip do professor.")
    return 0


if __name__ == "__main__":
    sys.exit(gerar() if sys.argv[1:] == ["gerar"] else conferir())
