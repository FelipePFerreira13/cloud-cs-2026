-- Criação da tabela de usuários
CREATE TABLE IF NOT EXISTS usuarios (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome  TEXT    NOT NULL,
    email TEXT    NOT NULL UNIQUE
);

-- Dados iniciais de exemplo
INSERT OR IGNORE INTO usuarios (nome, email) VALUES
    ('Alice Silva',   'alice@email.com'),
    ('Bruno Costa',   'bruno@email.com'),
    ('Carla Mendes',  'carla@email.com');
