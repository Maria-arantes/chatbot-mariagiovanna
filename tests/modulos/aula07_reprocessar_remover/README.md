# Aula 7 — testes de reprocessar e remover (do professor)

**Não altere nada nesta pasta.** O CI confere: um teste alterado ou apagado deixa o PR vermelho.

Cada aluno do grupo (1, 2 e 3) tem o seu arquivo de teste:

```
py -m pytest tests/modulos/aula07_reprocessar_remover/test_1_modelo_reprocessar.py   # aluno 1 (4 testes)
py -m pytest tests/modulos/aula07_reprocessar_remover/test_2_reprocessar.py          # aluno 2 (3 testes)
py -m pytest tests/modulos/aula07_reprocessar_remover/test_3_remover.py              # aluno 3 (4 testes)
```

No começo os 11 falham: é o esperado. A aula termina com 38 de 38 (os 27 da aula 6 + estes 11).

## Os TODOs da aula 7

Os métodos já existem no esqueleto, marcados `# AULA 7 — não mexa hoje` (hoje é o dia de mexer),
com `raise NotImplementedError("aula 7")`. As rotas não existem: escreva-as embaixo do comentário
"AULA 7" de `app/ingestao/rotas.py`.

| TODO | Onde | O que fazer | Aluno |
|---|---|---|---|
| 7 | `modelo.py` · `pode_reprocessar` | True só em FALHA e com menos de 3 tentativas com falha (`LIMITE_DE_TENTATIVAS`). Regras 1 e 3. | 1 |
| 8 | `modelo.py` · `reenviar` | Se não pode reprocessar: `raise TransicaoInvalidaError`. Vai para ENVIADO e limpa os trechos; as tentativas ficam (a nova é criada pelo `iniciar()`). Regras 2 e 4. | 1 |
| 9 | `servico.py` · `reprocessar` | `_buscar(id)` → `documento.reenviar()` → `self.processar(documento)` → devolve o documento. | 2 |
| 10 | `rotas.py` · POST `/documentos/{id}/reprocessar` | 200 com `como_json`; `DocumentoNaoEncontradoError` → 404; `TransicaoInvalidaError` → 409 (`HTTPException`, como o 415 da aula 6). Escreva logo abaixo da linha `# POST`. | 2 |
| 11 | `servico.py` · `remover` | `_buscar(id)`; só DISPONIVEL ou FALHA, senão `raise TransicaoInvalidaError`; `self.repositorio.remover(id)` (já pronto). Regras 5 e 6. | 3 |
| 12 | `rotas.py` · DELETE `/documentos/{id}` | 204 (`Response(status_code=204)`); 404; 409. Escreva no fim do arquivo, abaixo da linha `# DELETE`. | 3 |

| Aluno | User story | TODOs | Arquivo de teste |
|---|---|---|---|
| 1 | Reprocessar documento com falha [RF16] | 7 e 8 | `test_1_modelo_reprocessar.py` |
| 2 | Reprocessar documento com falha [RF16] | 9 e 10 | `test_2_reprocessar.py` (precisa dos TODOs 7 e 8: `git pull` depois do push do aluno 1) |
| 3 | Remover documento [RF17] | 11 e 12 | `test_3_remover.py` |

Os alunos 2 e 3 mexem em `servico.py` e `rotas.py`: cada um só no seu método e no seu lugar (acima),
e o `git pull` junta sem conflito.

Erro `NotImplementedError: aula 7`: o método ainda está vazio. Erro `assert 404 == 200` (ou 204, 409):
a rota ainda não existe.

Não use -k reprocessar nem -k remover para separar os testes: o -k também procura no nome desta pasta
e pega os 11. Os arquivos de exemplo são os da aula 6 (`tests/modulos/aula06_ingestao/arquivos/`).
