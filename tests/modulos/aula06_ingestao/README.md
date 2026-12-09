# Aula 6 — testes da ingestão (do professor)

**Não altere nada nesta pasta.** Os testes são o critério de pronto das user stories.

```
py -m pytest tests/modulos/aula06_ingestao -v
```

No começo quase tudo falha: é o esperado. Cada TODO feito faz o seu grupo de testes passar.
A aula termina quando **todos** passam.

| Arquivo de teste | TODO | Onde | User story |
|---|---|---|---|
| `test_1_estados.py` | 1 e 2 | `app/ingestao/modelo.py` | Enviar documento |
| `test_2_extracao.py` | 3 e 4 | `app/ingestao/extratores.py` | Enviar documento |
| `test_3_enviar_acompanhar.py` | 5 e 6 | `servico.py` e `rotas.py` | Enviar documento; Acompanhar situação |

Prontos, não mexam: `repositorio.py` (o banco), `fragmentador.py` e `enviar`/`listar` do serviço.
Marcados "AULA 7": reprocessar e remover. Os testes deles chegam no zip da aula 7.

Os arquivos de exemplo estão em `arquivos/`: um PDF com texto, um PDF longo,
um PDF escaneado (só imagem), um PDF corrompido, uma página HTML e um .docx.

Para pedir ajuda ao copiloto, anexe o teste que falha, o TODO e o diagrama:
`#file:tests/modulos/aula06_ingestao/test_1_estados.py #file:docs/modelo/estados-documento.md`
