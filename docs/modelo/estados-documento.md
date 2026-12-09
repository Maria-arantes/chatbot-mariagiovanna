```mermaid
flowchart TD
    inicio(( )) --> enviado[enviado]
    enviado -->|extrair| extraindo_texto(extraindo_texto)
    extraindo_texto --> |fragmentar|fragmentando(fragmentando)
    extraindo_texto --> |erro| falha[falha]
    fragmentando -->|transformar dados em vetores| gerando_embenddings[gerando_embenddings]
    fragmentando --> |erro| falha[falha]
    gerando_embenddings -->|sucesso| disponivel[disponivel]
    gerando_embenddings -->|erro| falha[falha]
    falha -->|"reprocessar (máx. 3x)"| enviado
    falha -->|"após 3 falhas"| fim((( )))
    disponivel --> fim
```
