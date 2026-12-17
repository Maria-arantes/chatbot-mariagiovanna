-- 001: as tabelas da aula 6 (documento, tentativa, trecho).
-- IF NOT EXISTS: num banco que já tem documentos, não muda nada.
CREATE TABLE IF NOT EXISTS documento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo TEXT NOT NULL,
    tipo TEXT NOT NULL,
    caminho TEXT NOT NULL,
    situacao TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tentativa (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    documento_id INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    data_hora TEXT NOT NULL,
    resultado TEXT NOT NULL,
    motivo_falha TEXT
);
CREATE TABLE IF NOT EXISTS trecho (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    documento_id INTEGER NOT NULL REFERENCES documento(id) ON DELETE CASCADE,
    ordem INTEGER NOT NULL,
    texto TEXT NOT NULL
);
