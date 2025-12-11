import mysql.connector
from werkzeug.security import check_password_hash, generate_password_hash
from config import *

#Função para de conectar com o banco de dados sql
def conectar():
    conexao = mysql.connector.connect(
    host="mariaottprestes.mysql.pythonanywhere-services.com",
    user="mariaottprestes",
    password="EncanTo16DoCe201905",
    database="mariaottprestes$doceencanto"
)
    if conexao.is_connected():
        print("Conexão com BD ok!")

    return conexao

#Função para listar todas as postagens
def listar_post():
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute("SELECT p.*, u.username, u.foto FROM post p INNER JOIN user u ON u.idUser = p.idUser WHERE u.ativo = 1 ORDER BY idPost DESC")
            return cursor.fetchall()
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return [] #Lista vazia

def listar_usuarios():
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute("SELECT * FROM user")
            return cursor.fetchall()
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return [] #Lista vazia

def adicionar_post(titulo, conteudo, idUser):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor()
            sql = "INSERT INTO post (titulo, conteudo, idUser) VALUES (%s, %s, %s)"
            cursor.execute(sql, (titulo, conteudo, idUser))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        conexao.rollback()
        print(f"ERRO DE BD! Erro: {erro}")
        return False
    
def adicionar_usuario(nome, usuario, senha, foto):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor()
            sql = "INSERT INTO user (nome, username, senha, foto) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (nome, usuario, senha, foto))
            conexao.commit()
            return True, None
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return False, erro
    
def verificar_usuario(usuario,senha):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            sql = "SELECT * FROM user WHERE username = %s;"
            cursor.execute(sql, (usuario,))
            usuario_encontrado = cursor.fetchone()
            if usuario_encontrado:
                if usuario_encontrado['senha'] == '1234' and senha == '1234':
                    return True, usuario_encontrado
                
                if check_password_hash(usuario_encontrado['senha'], senha):
                    return True, usuario_encontrado
                return False, None
            else:
                return False, None
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return False, None
    
def alterar_status(idUser):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            sql = "SELECT ativo from user WHERE idUser = %s;"
            cursor.execute(sql, (idUser,))
            status = cursor.fetchone()
             
            if status['ativo']:
                sql = "UPDATE user SET ativo = 0 WHERE idUser = %s"
            else:
                sql = "UPDATE user SET ativo = 1 WHERE idUser = %s"

            cursor.execute(sql, (idUser,))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        conexao.rollback()
        print(f"ERRO DE BD! Erro: {erro}")
        return False
    
def delete_usuario(idUser):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor()
            sql = "DELETE FROM user WHERE idUser = %s"
            cursor.execute(sql, (idUser,))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return False
    
def atualizar_post(titulo,conteudo,idPost):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            sql = "UPDATE post SET titulo=%s, conteudo=%s WHERE idPost=%s"
            cursor.execute(sql, (titulo, conteudo, idPost))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        conexao.rollback()
        print(f"ERRO DE BD! Erro: {erro}")
        return False
    
def totais():
    try:
        with conectar() as conexao:
            cursor = conexao.cursor()
            cursor.execute("SELECT * FROM vw_total_posts")
            total_posts = cursor.fetchone()
            
            cursor.execute("SELECT * FROM vw_total_usuarios")
            total_usuarios = cursor.fetchone()
            return total_posts, total_usuarios
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return None, None
    
def reset_senha(idUser):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            # Usar hash para a senha padrão também
            senha_hash = generate_password_hash("1234")
            sql = "UPDATE user SET senha = %s WHERE idUser = %s"
            cursor.execute(sql, (senha_hash, idUser))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        conexao.rollback()
        return False
    
def alterar_senha(senha_hash, idUser):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            sql = "UPDATE user SET senha = %s WHERE idUser = %s"
            cursor.execute(sql, (senha_hash, idUser))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        conexao.rollback()
        return False
    
def editar_perfil(nome,user,nome_foto,idUser):
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            if nome_foto:
                sql = "UPDATE user SET nome=%s, username=%s, foto=%s WHERE idUser=%s"
                cursor.execute(sql, (nome, user, nome_foto, idUser))
            else:
                sql = "UPDATE user SET nome=%s, username=%s WHERE idUser=%s"
                cursor.execute(sql, (nome, user, idUser))
            conexao.commit()
            return True
    except mysql.connector.Error as erro:
        conexao.rollback()
        print(f"ERRO DE BD! Erro: {erro}")
        return False