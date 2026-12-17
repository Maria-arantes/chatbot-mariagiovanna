-- 004: a resposta de cada pergunta (RF09).
CREATE TABLE resposta (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pergunta_id INTEGER NOT NULL UNIQUE REFERENCES pergunta(id) ON DELETE CASCADE,
    texto TEXT NOT NULL
);
