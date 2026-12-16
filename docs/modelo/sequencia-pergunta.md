sequenceDiagram
    actor Usuário
    participant pagina.html
    participant rotas
    participant ServicoPergunta
    participant RepositorioConversa
    participant BuscaPalavraChave
    participant citacao

    Usuário->>pagina.html: Digita e envia a pergunta
    pagina.html->>rotas: POST /sessoes/{id}/perguntas
    rotas->>ServicoPergunta: perguntar(id, texto)

    ServicoPergunta->>RepositorioConversa: buscar_sessao(id)
    RepositorioConversa-->>ServicoPergunta: Devolve a sessão

    alt Sessão não existe
        ServicoPergunta-->>rotas: Erro 404
        rotas-->>pagina.html: HTTP 404
        pagina.html-->>Usuário: Exibe erro
    else Sessão existe

        alt Sessão expirada (mais de 30 min)
            ServicoPergunta->>RepositorioConversa: Criar nova sessão
            RepositorioConversa-->>ServicoPergunta: Devolve nova sessão
        else Sessão ativa
            Note over ServicoPergunta,RepositorioConversa: Utiliza a sessão existente
        end

        ServicoPergunta->>BuscaPalavraChave: buscar(texto)
        BuscaPalavraChave->>RepositorioConversa: trechos_disponiveis()
        RepositorioConversa-->>BuscaPalavraChave: Devolve os trechos
        BuscaPalavraChave-->>ServicoPergunta: Devolve até 3 trechos ordenados

        alt Foram encontrados trechos
            ServicoPergunta->>citacao: citar(trechos)
            citacao-->>ServicoPergunta: Devolve as citações
        else Nenhum trecho encontrado
            Note over ServicoPergunta: Resposta "Não encontrei", sem citações
        end

        ServicoPergunta->>RepositorioConversa: registrar(sessão, pergunta, resposta, citações)
        RepositorioConversa-->>ServicoPergunta: Confirma registro

        ServicoPergunta-->>rotas: Devolve resposta e citações
        rotas-->>pagina.html: HTTP 201
        pagina.html-->>Usuário: Mostra resposta e fontes
    end