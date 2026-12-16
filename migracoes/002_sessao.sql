-- 002: a conversa do Usuário com o chatbot (RF01, RF18).
CREATE TABLE sessao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    criada_em TEXT NOT NULL,
    ultima_mensagem_em TEXT NOT NULL
);
