DROP DATABASE IF EXISTS blog_maria;
CREATE DATABASE blog_maria;

USE blog_maria;

CREATE TABLE user (
    idUser INT PRIMARY KEY AUTO_INCREMENT,
    nome VARCHAR(50) NOT NULL,
    username VARCHAR(15) NOT NULL UNIQUE,
    senha VARCHAR(255) NOT NULL,
    foto VARCHAR(100),
    dataCadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ativo BOOLEAN NOT NULL DEFAULT 1
);

CREATE TABLE post(
    idPost INT PRIMARY KEY AUTO_INCREMENT,
    titulo VARCHAR(50) NOT NULL,
    conteudo TEXT NOT NULL,
    dataPost TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    idUser INT,
    FOREIGN KEY (idUser) REFERENCES user(idUser)
    ON DELETE CASCADE
);

-- CORREÇÕES APLICADAS:
-- INSERT INTO user (nome, username, senha) VALUES ("teste", "teste", "teste");

-- ALTER TABLE user 
-- ADD ativo BOOLEAN NOT NULL DEFAULT 1;

ALTER TABLE post 
ADD FOREIGN KEY (idUser) REFERENCES user(idUser) 
ON DELETE CASCADE;

CREATE VIEW vw_total_post AS
SELECT
    COUNT(*) AS total_posts
FROM post p
JOIN user u ON p.idUser = u.idUser
WHERE 
u.ativo = 1;

CREATE VIEW vw_usuarios AS
SELECT 
    COUNT(*) AS total_usuarios
FROM user
WHERE ativo = 1;

DELETE FROM user WHERE idUser = 0;

SELECT * FROM post;