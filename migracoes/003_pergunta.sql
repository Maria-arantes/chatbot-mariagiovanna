-- 003: cada pergunta feita numa sessão (RF09, RF10).
CREATE TABLE pergunta (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sessao_id INTEGER NOT NULL REFERENCES sessao(id) ON DELETE CASCADE,
    texto TEXT NOT NULL,
    data_hora TEXT NOT NULL
);
