# Aula 8 — testes da pergunta e busca (do professor)

**Não altere nada nesta pasta.** O CI confere: um teste alterado ou apagado deixa o PR vermelho.

Igual à aula 7: cada pessoa do grupo tem o seu arquivo de teste e os seus TODOs.

```
py -m pytest tests/modulos/aula08_pergunta_busca/test_0_base.py      # todos: já passa (3 testes)
py -m pytest tests/modulos/aula08_pergunta_busca/test_1_sessao.py    # Iniciar sessão (6 testes)
py -m pytest tests/modulos/aula08_pergunta_busca/test_2_pergunta.py  # Fazer pergunta (9 testes)
py -m pytest tests/modulos/aula08_pergunta_busca/test_3_citacao.py   # Citar a fonte (5 testes)
```

No começo, 20 falham: é o esperado. A aula termina com tudo verde (os da aula 6 e 7 + estes 23).

Cada arquivo não depende dos TODOs das outras pessoas: o que é de outra pessoa é trocado por
um dublê (monkeypatch) dentro do teste. Cada um pode terminar o seu sem esperar ninguém.

## Os TODOs da aula 8

Os métodos já existem, marcados `# AULA 8 — TODO N`, com `raise NotImplementedError("aula 8")`
(na página, uma mensagem "TODO 19/20"). Ninguém mexe em `app/ingestao/`.

| TODO | Onde | O que fazer | Card |
|---|---|---|---|
| 13 | `modelo.py` · `Sessao.encerrada(agora)` | True se a última mensagem foi há mais de `TEMPO_LIMITE` (30 min). Regra 3 (RF18). | Iniciar sessão |
| 14 | `rotas.py` · POST `/sessoes` e GET `/sessoes/{id}` | 201 com `{"id", "saudacao": SAUDACAO}`; 200 com `{"id", "mensagens": [...]}` (use `mensagem_json`); sessão inexistente → 404. Regras 1 e 2 (RF01, RF10). | Iniciar sessão |
| 15 | `busca.py` · `BuscaPalavraChave.buscar` | Até k trechos com palavras da pergunta (use `palavras()`); mais palavras em comum primeiro; nenhuma → lista vazia. Regra 4 (RF06). | Fazer pergunta |
| 16 | `servico_pergunta.py` · `perguntar` | Sessão inexistente → `SessaoNaoEncontradaError`; encerrada → abre outra; busca; sem trecho → `NAO_ENCONTREI`; grava com `repositorio.registrar`. Regras 2, 3, 6 e 9 (RF09, RF18). | Fazer pergunta |
| 17 | `citacao.py` · `citar` | Uma `Citacao` por trecho, na mesma ordem, sem repetir o mesmo trecho. Regra 5 (RF07). | Citar a fonte |
| 18 | `citacao.py` · `formatar` | `receitas.pdf, trecho 3: "começo do texto…"` — no máximo `LIMITE_RESUMO` caracteres, sem cortar palavra. Regra 5 (RF07). | Citar a fonte |
| 19 | `app/pagina.html` · `iniciar()` | Ao abrir a página: POST `/sessoes`, guarda o id, mostra a saudação. Regra 8 (RF01). | Conversar pela tela |
| 20 | `app/pagina.html` · `enviar(texto)` | Mostra a pergunta, POST `/sessoes/{id}/perguntas`, guarda o `sessao_id` que voltou, mostra a resposta e as citações. Regra 8 (RF07). | Conversar pela tela |

| Card | TODOs | Arquivo de teste | Arquivos que você muda |
|---|---|---|---|
| Iniciar sessão [RF01, RF10, RF18] | 13 e 14 | `test_1_sessao.py` | `modelo.py`, `rotas.py` |
| Fazer pergunta [RF06, RF09] | 15 e 16 | `test_2_pergunta.py` | `busca.py`, `servico_pergunta.py` |
| Citar a fonte [RF07] | 17 e 18 | `test_3_citacao.py` | `citacao.py` |
| Conversar pela tela [RNF07, parcial] | 19 e 20 | — (conversar pela página: 127.0.0.1:8000) | `app/pagina.html` |

Cada pessoa mexe só nos seus arquivos: o `git pull` junta sem conflito.

Erro `NotImplementedError: aula 8`: o método ainda está vazio. Erro `assert 404 == 201` (ou 200):
a rota ainda não existe.

Não use `-k sessao` nem `-k pergunta` para separar os testes: o -k também procura no nome desta
pasta. Use o caminho do arquivo, como acima. Os arquivos de exemplo são os da aula 6.

## O prompt de cada card (Copilot, modo Agent)

Copie o do seu card. Se o `#file:` não completar, arraste os arquivos para o chat.

**Iniciar sessão**
```
#file:app/pergunta/modelo.py #file:app/pergunta/rotas.py #file:tests/modulos/aula08_pergunta_busca/README.md #file:tests/modulos/aula08_pergunta_busca/test_1_sessao.py

Implemente os TODOs 13 e 14 descritos no README. Os testes estão em test_1_sessao.py. Altere só os anexos; não altere os testes.
```

**Fazer pergunta**
```
#file:app/pergunta/busca.py #file:app/pergunta/servico_pergunta.py #file:tests/modulos/aula08_pergunta_busca/README.md #file:tests/modulos/aula08_pergunta_busca/test_2_pergunta.py #file:docs/modelo/sequencia-pergunta.md

Implemente os TODOs 15 e 16 descritos no README, seguindo o diagrama de sequência. Altere só os anexos; não altere os testes.
```

**Citar a fonte**
```
#file:app/pergunta/citacao.py #file:tests/modulos/aula08_pergunta_busca/README.md #file:tests/modulos/aula08_pergunta_busca/test_3_citacao.py

Implemente os TODOs 17 e 18 descritos no README. Os testes estão em test_3_citacao.py. Altere só os anexos; não altere os testes.
```

**Conversar pela tela**
```
#file:app/pagina.html #file:docs/modelo/sequencia-pergunta.md

Implemente iniciar() e enviar() (TODOs 19 e 20) seguindo os comentários e o diagrama. Use fetch e a função mostrar(), que já existe. Altere só pagina.html.
```
