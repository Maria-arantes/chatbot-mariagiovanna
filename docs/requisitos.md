# Requisitos — Assistente de dúvidas (chatbot com RAG)

Especificação base, igual para todos os grupos. As colunas indicam o que precisa estar pronto no checkpoint da aula 9 e na entrega final.

## Requisitos funcionais

| ID | Requisito | Aula 9 | Final |
|---|---|:-:|:-:|
| RF01 | Iniciar uma sessão de perguntas e receber saudação inicial do chatbot. | ✓ | ✓ |
| RF02 | Enviar um documento (PDF ou HTML) para ingestão na base de conhecimento do grupo. | ✓ | ✓ |
| RF03 | Extrair o texto do documento enviado e registrar o resultado da extração (sucesso/falha). | ✓ | ✓ |
| RF04 | Fragmentar o texto extraído em trechos (chunks) de tamanho controlado. | — | ✓ |
| RF05 | Gerar embedding de cada trecho e indexá-lo num banco vetorial de verdade. | — | ✓ |
| RF06 | Responder uma pergunta em linguagem natural buscando primeiro os trechos mais relevantes (por palavra-chave no checkpoint da aula 9; por similaridade vetorial na entrega final). | ✓ | ✓ |
| RF07 | Citar, junto da resposta, o(s) documento(s) e trecho(s) usados como fonte. | ✓ | ✓ |
| RF08 | Indicar explicitamente quando a base não contém informação suficiente para responder, em vez de inventar uma resposta. | — | ✓ |
| RF09 | Persistir documentos, trechos (metadados/texto), perguntas e respostas em banco relacional. | ✓ | ✓ |
| RF10 | Manter o histórico de perguntas e respostas de uma sessão (não perder contexto a cada mensagem). | ✓ | ✓ |
| RF11 | Oferecer um painel para o Curador visualizar os documentos da base e o status de ingestão de cada um. | — | ✓ |
| RF12 | Usar um domínio de conhecimento e um datalake próprios do grupo — não uma base compartilhada. | ✓ | ✓ |
| RF13 | Gerar a resposta final chamando uma LLM real (Groq/Gemini) a partir dos trechos recuperados — busca sem LLM basta no checkpoint da aula 9; o RAG completo (busca vetorial + LLM) é obrigatório na entrega final. | — | ✓ |
| RF14 | *(opcional)* Permitir que o Usuário avalie cada resposta (útil / não útil) e persistir esse feedback. | — | — |
| RF15 | Permitir ao Curador fazer perguntas em linguagem natural sobre os dados do sistema (txt2sql), mostrando o SQL gerado junto do resultado. | — | ✓ |
| RF16 | Permitir ao Curador reprocessar um documento com falha, guardando o motivo de cada falha; depois de três tentativas sem sucesso, o documento fica bloqueado. | ✓ | ✓ |
| RF17 | Permitir ao Curador remover um documento da base, junto com os seus trechos e o que estiver indexado deles. | ✓ | ✓ |
| RF18 | Encerrar a sessão depois de 30 minutos sem mensagens; uma nova pergunta abre outra sessão. | — | ✓ |

## Requisitos não funcionais

| ID | Requisito | Exigido a partir da |
|---|---|---|
| RNF01 | Portabilidade — o sistema sobe com `docker compose up` em qualquer máquina com Docker, sem passo manual extra. | Aula 9 |
| RNF02 | Implantação contínua — todo push na main roda testes e publica automaticamente em produção se eles passarem. | Aula 9 |
| RNF03 | Disponibilidade — a URL pública responde em até ~1 min após período de inatividade (limite aceito do plano gratuito). | Aula 9 |
| RNF04 | Segurança de credenciais — nenhuma senha, chave de API ou string de conexão versionada no repositório. | Aula 9 |
| RNF05 | *(opcional)* Persistência — os dados sobrevivem a reinicializações e reimplantações, com o banco no PostgreSQL da Aiven, com pgvector. Sem ela, os documentos versionados são reprocessados ao subir o sistema e o histórico de perguntas se perde a cada deploy. | Opcional |
| RNF06 | Tempo de resposta — até 3s por mensagem com busca por palavra-chave (aula 9); até 8s com busca vetorial e chamada à LLM (entrega final). | Aula 13 |
| RNF07 | Usabilidade — interface utilizável em navegador comum, sem instalação, com layout responsivo mínimo. | Aula 13 |
| RNF08 | Rastreabilidade — cada user story implementada corresponde a uma issue fechada e um commit/PR identificável. | Aula 9 |
| RNF09 | Observabilidade mínima — toda mudança de estado na ingestão de um documento é registrada em log estruturado; toda pergunta registra os trechos recuperados e suas relevâncias, o guardrail acionado (se houver), o tempo de resposta e as chamadas à LLM. | Aula 13 |
| RNF10 | Confiabilidade do pipeline — o CI bloqueia o deploy se algum teste automatizado falhar. | Aula 9 |
| RNF11 | Testes automatizados — toda funcionalidade principal tem testes, incluindo testes de integração (aula 13), com a LLM substituída por um mock. | Aula 13 |
| RNF12 | Reconstrutibilidade do índice vetorial — o índice pode ser inteiramente reconstruído a partir dos documentos originais e dos metadados no banco relacional, sem depender de estado não versionado. | Aula 13 |
| RNF13 | Guardrails — pergunta fora do tema é recusada; resposta sem fonte não é exibida; o texto dos documentos entra no prompt como dado, nunca como instrução; o SQL gerado só executa se for uma única consulta de leitura, numa conexão só de leitura. | Aula 13 |
| RNF14 | Acesso do Curador — as rotas do Curador (enviar, reprocessar e remover documentos, painel e consultas em linguagem natural) exigem uma senha única, guardada em variável de ambiente (HTTP Basic). Sem cadastro de contas nem papéis; quem pergunta continua anônimo. | Aula 9 |

## Escopo negativo — o que fica de fora

- Login de quem pergunta — o Usuário é anônimo; o Curador entra com uma senha única (RNF14), sem cadastro de contas.
- OCR de documentos escaneados ou imagens — só PDFs com texto extraível e páginas HTML.
- Treinamento de modelo de embeddings ou de LLM próprio — sempre via biblioteca/API de terceiros já treinada, nunca fine-tuning.
- Mais de um domínio de conhecimento por grupo — cada grupo mantém uma única base temática.
- Múltiplos idiomas.
- Interface de voz ou áudio.
- Aplicativo mobile nativo — só web.
- Alta disponibilidade, múltiplas réplicas ou balanceamento de carga.
- Conformidade legal completa (LGPD, direitos autorais dos documentos usados) — só discussão conceitual.
- Multi-tenancy.
- Painel administrativo com papéis e permissões — só uma visualização simples para o Curador.
- Arquitetura multiagente — discutida na aula 13, implementada só como desafio opcional.
