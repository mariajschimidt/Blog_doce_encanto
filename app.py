from flask import Flask, render_template, request, redirect, flash, session
from db import *
import mysql.connector
import os
from werkzeug.security import generate_password_hash, check_password_hash
from config import *

#Acessar as variáveis
secret_key = SECRET_KEY
usuario_admin = USUARIO_ADMIN
senha_admin = SENHA_ADMIN

# Informa o tipo do app
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static/uploads')
app.secret_key = SECRET_KEY #chave secreta

#Configurar pasta de upload
app.config['UPLOAD_FOLDER'] = 'static/uploads/'

# Rota página inicial
@app.route('/')
def index():
    postagens = listar_post()
    return render_template('index.html', postagens=postagens)

#Rota do form de postagem
@app.route('/novopost', methods=['GET','POST'])
def novopost():
    if request.method == 'GET':
        return redirect('/')
    else:
        titulo = request.form['titulo'].strip()
        conteudo = request.form['conteudo'].strip()
        idUser = request.form.get('idUser', session.get('idUser'))
        
        if not titulo or not conteudo:
            flash ("Preencha todos os campos!")
            return redirect('/')
        
        post = adicionar_post(titulo,conteudo,idUser)

        if post: 
            flash ("Post realizado com sucesso")
        else:
            flash ("ERRO! Falha ao postar!")

        #encaminhar para a rota da página inicial
        return redirect('/')

# Rota para editar post
@app.route('/editarpost/<int:idPost>', methods=['GET', 'POST'])
def editarpost(idPost):
    if 'usuario' not in session or 'admin' in session:
        return redirect('/')
    
    # checar a autoria da postagem
    with conectar() as conexao:
        cursor = conexao.cursor(dictionary=True)
        cursor.execute(f"SELECT idUser FROM post WHERE idPost = {idPost}")
        autor = cursor.fetchone()

        if not autor or autor['idUser'] != session.get('idUser'):
            print("Você não tem permissão para editar este post!")
            return redirect('/')

    if request.method == 'GET':
        try:
            with conectar() as conexao:
                cursor = conexao.cursor(dictionary=True)
                cursor.execute(f"SELECT * FROM post WHERE idPost = {idPost}")
                post =  cursor.fetchone()
                postagens = listar_post()
                print(postagens)
                return render_template('index.html', postagens=postagens, post=post)
        except mysql.connector.Error as erro:
            print(f"ERRO DE BD! Erro: {erro}")
            flash ("ERRO! Tente novamente mais tarde!")
            return redirect ('/') 
    #Gravar os dados alterados
    if request.method == 'POST':
    #Pegando informações do formulário
        titulo = request.form['titulo'].strip()
        conteudo = request.form['conteudo'].strip()
        
        if not titulo or not conteudo:
            flash ("Preencha todos os campos!")
            return redirect(f'/editarpost/{idPost}')
        
        sucesso = atualizar_post(titulo,conteudo,idPost)

        if sucesso:
            flash ("Post atualizado com sucesso")
        else:
            flash ("ERRO! Falha ao atualizar post! Tente novamente mais tarde.")
        return redirect('/')

# Rota para excluir post
@app.route('/excluirpost/<int:idPost>')
def excluirpost(idPost):
    if not session:
        print("Usuário não autorizado acessando rota excluir.")
        return redirect('/')

    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            
            # 1. Se não for admin, verificar se é o autor do post.
            if "admin" not in session:
                # O nome da coluna no banco de dados é 'idUser'
                cursor.execute(f"SELECT idUser FROM post WHERE idPost = {idPost}")
                autor_post = cursor.fetchone()
                
                # A chave na session é 'idUser'
                id_usuario_sessao = session.get('idUser')
                
                # Verifica se o post existe E se o ID do autor NÃO é igual ao ID do usuário logado
                if not autor_post or str(autor_post.get('idUser')) != str(id_usuario_sessao):
                    print("Tentativa de exclusão inválida: Usuário não é o autor nem admin.")
                    flash('Você não tem permissão para excluir este post!')
                    return redirect('/')

            # Se for admin OU o autor, a exclusão prossegue
            cursor.execute(f"DELETE FROM post WHERE idPost = {idPost}")
            conexao.commit()
            flash('Post excluído com sucesso!')

            if 'admin' in session:
                return redirect('/dashboard')
            else:
                return redirect('/')

    except mysql.connector.Error as erro:
        conexao.rollback()
        print(f"ERRO DE BD! Erro: {erro}")
        flash('Ops! Tente mais tarde!')
        return redirect('/')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    
    elif request.method == 'POST':
        user = request.form['user'].lower() .strip()
        senha = request.form['senha'].strip()
    
        if not user or not senha:
            flash("Preencha todos os campos!")
            return redirect('/login')
        
        if user == USUARIO_ADMIN and senha == SENHA_ADMIN:
            session['admin'] = True
            return redirect('/dashboard')

        resultado, usuario_encontrado = verificar_usuario(user, senha)
        if resultado:
            if usuario_encontrado['ativo'] == 0:
                flash("Usuário bloqueado! Contate o administrador.")
                return redirect('/login')
            
            if usuario_encontrado['senha'] == '1234':
                session['idUser'] = usuario_encontrado['idUser']
                return render_template("nova_senha.html")
            
            session['usuario'] = usuario_encontrado['username']
            session['idUser'] = usuario_encontrado['idUser']
            session['foto'] = usuario_encontrado['foto']

            flash("Login realizado com sucesso!")
            return redirect('/')

        else:
            flash("Usuário ou senha inválidos!")
            return redirect('/login')

#Função para listar todas as usuários
def listar_usuarios():
    try:
        with conectar() as conexao:
            cursor = conexao.cursor(dictionary=True)
            cursor.execute("SELECT * FROM user")
            return cursor.fetchall()
    except mysql.connector.Error as erro:
        print(f"ERRO DE BD! Erro: {erro}")
        return [] #Lista vazia
    
#Área do(a) admin
@app.route('/dashboard')
def dashboard():
    # Bloqueio para acessos indevidos
    if not session or "admin" not in session:
        return redirect('/')
    
    usuarios = listar_usuarios()
    posts = listar_post()
    
    # CORREÇÃO: Usa o tamanho das listas para calcular os totais
    total_usuarios = len(usuarios)
    total_posts = len(posts)

    return render_template('dashboard.html', posts=posts, usuarios=usuarios, total_posts=total_posts, total_usuarios=total_usuarios)
    
#Rota para logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

#Rota para cadastro de usuários
@app.route('/cadastro', methods=['GET', 'POST'])
def cadastro():

    if request.method == 'GET':
        return render_template('cadastro.html')
    
    elif request.method == "POST":
        nome = request.form['nome'].strip()
        usuario = request.form['user'].lower() .strip()
        senha = request.form['senha'].strip()

        if not nome or not usuario or not senha:
            flash('Preencha todos os campos!')
            return redirect ('/cadastro')
        
        senha_hash = generate_password_hash(senha)

        foto = "default.png"
        resultado, erro = adicionar_usuario(nome, usuario, senha_hash, foto)

        if resultado:
            flash("Usuário Cadastrado com sucesso!")
            return redirect('/login')
        elif erro.errno == 1062:
            flash("Nome de usuário já existe! Escolha outro.")
            return redirect('/cadastro')
        else:
            flash("Erro ao cadastrar usuário!")
            return redirect('/cadastro')

#Essa rota para alterar o status do usuário
@app.route('/usuario/status/<int:idUser>')
def status_usuario(idUser):
    if not session:
        return redirect('/')
    
    sucesso = alterar_status(idUser)

    if sucesso:
        flash("Status do usuário alterado com sucesso!")
    else:
        flash("Erro ao alterar status do usuário!")
    return redirect('/dashboard')

#ROTA PARA EXCLUIR USUÁRIO
@app.route('/usuario/excluir/<int:idUser>')
def excluir_usuario(idUser):
    # CORREÇÃO: A verificação deve ser para 'admin' e não 'adm'
    if 'admin' not in session: 
        return redirect('/')
    
    sucesso = delete_usuario(idUser)

    if sucesso:
        flash("Usuário excluído com sucesso!")
    else:
        flash("Erro ao excluir usuário!")
    return redirect('/dashboard')


#Rota para resetar senha - CORRIGIDA
@app.route('/usuario/reset/<int:idUser>')
def reset(idUser):
    if 'admin' not in session:
        flash("Acesso não autorizado!")
        return redirect('/')
    
    sucesso = reset_senha(idUser)

    if sucesso:
        flash("Senha resetada com sucesso para '1234'!")
    else:
        flash("Erro ao resetar senha!")
    return redirect('/dashboard')

# Rota para alterar senha (admin) - NOVA
@app.route('/usuario/alterarsenha/<int:idUser>', methods=['GET', 'POST'])
def alterar_senha_admin(idUser):
    if 'admin' not in session:
        flash("Acesso não autorizado!")
        return redirect('/')
    
    if request.method == 'GET':
        return render_template('nova_senha.html', idUser=idUser)
    
    elif request.method == 'POST':
        senha = request.form['senha'].strip()
        confirmacao = request.form['confirmacao'].strip()
        
        if not senha or not confirmacao:
            flash("Preencha todos os campos!")
            return render_template('nova_senha.html', idUser=idUser)
        
        if senha != confirmacao:
            flash("As senhas não coincidem!")
            return render_template('nova_senha.html', idUser=idUser)
        
        if len(senha) < 4:
            flash("A senha deve ter pelo menos 4 caracteres!")
            return render_template('nova_senha.html', idUser=idUser)
        
        senha_hash = generate_password_hash(senha)
        sucesso = alterar_senha(senha_hash, idUser)
        
        if sucesso:
            flash("Senha alterada com sucesso!")
            return redirect('/dashboard')
        else:
            flash("Erro ao alterar senha!")
            return render_template('alterar_senha_admin.html', idUser=idUser)

# Rota para salvar a nova senha (usuário comum) - CORRIGIDA
@app.route('/usuario/novasenha', methods=['GET', 'POST'])
def novasenha():
    if 'idUser' not in session:
        return redirect('/login')
    
    if request.method == 'GET':
        return render_template("nova_senha.html")

    if request.method == 'POST':
        senha = request.form['senha'].strip()
        confirmacao = request.form['confirmacao'].strip()
        
        if not senha or not confirmacao:
            flash("Preencha todos os campos!")
            return render_template("nova_senha.html")
        
        if senha != confirmacao:
            flash("As senhas não coincidem!")
            return render_template("nova_senha.html")
        
        if len(senha) < 4:
            flash("A senha deve ter pelo menos 4 caracteres!")
            return render_template("nova_senha.html")
        
        senha_hash = generate_password_hash(senha)
        idUser = session['idUser']
        sucesso = alterar_senha(senha_hash, idUser)
        
        if sucesso:
            flash("Senha alterada com sucesso!")
            if 'usuario' in session:
                return redirect('/perfil')
            
            return redirect('/login')
        else:
            flash("Erro ao alterar senha! Tente novamente mais tarde.")
            return render_template("nova_senha.html")
        
#Rota perfil
@app.route('/perfil', methods=['GET', 'POST'])
def perfil():
    if 'idUser' not in session:
        print("Acesso não autorizado à página de perfil.")
        return redirect('/')
    
    if request.method == 'GET':
        print("Acessando página de perfil.")
        lista_usuarios = listar_usuarios()
        usuario = None
        for u in lista_usuarios:
            if u['idUser'] == session['idUser']:
                usuario = u
                break

        return render_template('perfil.html', nome=usuario['nome'], 
                                              user= usuario['username'], 
                                              foto=usuario['foto'])
    if request.method == 'POST':
        nome = request.form['nome'].strip()
        user = request.form['user'].strip()
        foto = request.files['foto']
        idUser = session['idUser']
        nome_foto = None

        if not nome or not user:
            flash("Preencha todos os campos!")
            return redirect('/perfil')
        if foto:
            if foto.filename == '':
                flash('Arquivo de foto inválido!')
                return redirect('/perfil')
            extensao = foto.filename.rsplit('.', 1)[-1].lower()
            if extensao not in ('png', 'jpg', 'jpeg', 'webp'):
                flash('Formato de imagem não suportado!')
                return redirect('/perfil')
            if len(foto.read()) > 2 * 1024 * 1024:
                flash('Arquivo de imagem muito grande! Máximo 2MB.')
                return redirect('/perfil')
            
            foto.seek(0)
            nome_foto = f"{idUser}.{extensao}"

            

        sucesso = editar_perfil(nome,user,nome_foto,idUser)
        if sucesso:
            if foto:
                caminho_completo = os.path.join(app.config['UPLOAD_FOLDER'], nome_foto)
                foto.save(caminho_completo)
            flash("Dados alterados com sucesso!")
            flash("Perfil atualizado com sucesso!")
        else:
            flash("Erro ao atualizar perfil!")
        return redirect('/perfil')


#ERRO 404
@app.errorhandler(404)
def pagina_nao_encontrada(error):
    return render_template('erro404.html')

# ERRO 500 - Erro interno do servidor
@app.errorhandler(500)
def erro_interno_servidor(error):
    return render_template('erro500.html')
        
# Sempre no Final do arquivo
if __name__ == "__main__":
    app.run(debug=True)