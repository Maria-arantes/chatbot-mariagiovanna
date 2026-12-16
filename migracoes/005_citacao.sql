-- 005: os trechos citados em cada resposta (RF07).
-- O trecho é identificado por documento + ordem: o id da tabela trecho muda
-- quando o documento é reprocessado.
CREATE TABLE citacao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resposta_id INTEGER NOT NULL REFERENCES resposta(id) ON DELETE CASCADE,
    documento_id INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    trecho_ordem INTEGER NOT NULL
);
