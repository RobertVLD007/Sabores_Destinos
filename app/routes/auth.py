from flask import Blueprint, request, redirect, url_for, session, flash, jsonify
from functools import wraps
from werkzeug.datastructures import MultiDict
from app.models import models
from app.forms.auth import LoginForm, RegistroForm

auth = Blueprint('auth', __name__)


# ==================== HELPERS ====================

def _is_json_request():
    """Detecta se a requisição espera resposta JSON."""
    return request.is_json or request.content_type == 'application/json'


def _get_form_data():
    """Extrai dados da requisição como MultiDict (compatível com WTForms).
    Funciona tanto para form POST (SSR) quanto para JSON (API).
    """
    if _is_json_request():
        raw = request.get_json(silent=True) or {}
        return raw, MultiDict(raw)
    return None, request.form


def _sanitize_string_fields(raw_data, fields):
    """Valida que todos os campos esperados são strings (anti NoSQL injection).
    Retorna (True, None) se válido, ou (False, erro_msg) se inválido.
    """
    if raw_data is None:
        return True, None  # form POST — já são strings
    for field in fields:
        value = raw_data.get(field)
        if value is not None and not isinstance(value, str):
            return False, f"Campo '{field}' deve ser uma string."
    return True, None


def _error_response(message, status_code=400):
    """Retorna erro no formato adequado (JSON ou flash+redirect)."""
    if _is_json_request():
        return jsonify({'error': message}), status_code
    flash(message, 'error')
    return redirect(url_for('main.index'))


def _success_response(data, status_code=200, redirect_url=None, flash_msg=None):
    """Retorna sucesso no formato adequado (JSON ou flash+redirect)."""
    if _is_json_request():
        return jsonify(data), status_code
    if flash_msg:
        flash(flash_msg, 'success')
    return redirect(redirect_url or url_for('main.index'))


# ==================== DECORATORS ====================

def login_required(f):
    """Decorator para rotas que requerem autenticação (Sessão)"""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Você precisa estar logado para acessar esta página.', 'error')
            return redirect(url_for('main.index'))
        
        user_id = session['user_id']
        usuario = models.buscar_usuario_por_id(user_id)
        if not usuario:
            session.pop('user_id', None)
            flash('Usuário não encontrado. Faça login novamente.', 'error')
            return redirect(url_for('main.index'))
            
        kwargs['usuario'] = usuario
        kwargs['user_id'] = user_id
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    """Decorator para rotas que requerem role admin"""
    @login_required
    @wraps(f)
    def decorated(*args, **kwargs):
        usuario = kwargs.get('usuario', {})
        if usuario.get('role') != 'admin':
            flash('Acesso restrito a administradores.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated


# ==================== ROTAS ====================

@auth.route('/register', methods=['POST'])
def register():
    """Cria uma nova conta — suporta Form POST (SSR) e JSON (API)."""
    raw_data, form_data = _get_form_data()
    
    # Anti NoSQL injection: validar que campos são strings
    valid, error = _sanitize_string_fields(raw_data, ['email', 'password', 'nome'])
    if not valid:
        return _error_response(error, 400)
    
    # Validação WTForms
    form = RegistroForm(form_data)
    if not form.validate():
        errors = '; '.join([msg for field_errors in form.errors.values() for msg in field_errors])
        return _error_response(errors, 400)
    
    # Dados validados
    email = form.email.data.strip().lower()
    password = form.password.data
    nome = form.nome.data.strip()
    
    # Verificar duplicata
    if models.buscar_usuario_por_email(email):
        return _error_response('Email já cadastrado.', 400)
    
    # Criar usuário
    user_id = models.criar_usuario(email, password, nome)
    if not user_id:
        return _error_response('Erro ao criar conta.', 500)
    
    # Resposta
    session['user_id'] = str(user_id)
    
    return _success_response(
        data={
            'success': True,
            'user': {'email': email, 'nome': nome, 'role': 'user'},
        },
        status_code=201,
        flash_msg=f'Bem-vindo, {nome}! Sua conta foi criada com sucesso.'
    )


@auth.route('/login', methods=['POST'])
def login():
    """Faz login — suporta Form POST (SSR) e JSON (API)."""
    raw_data, form_data = _get_form_data()
    
    # Anti NoSQL injection
    valid, error = _sanitize_string_fields(raw_data, ['email', 'password'])
    if not valid:
        return _error_response(error, 400)
    
    # Validação WTForms
    form = LoginForm(form_data)
    if not form.validate():
        errors = '; '.join([msg for field_errors in form.errors.values() for msg in field_errors])
        return _error_response(errors, 400)
    
    email = form.email.data.strip().lower()
    password = form.password.data
    
    # Verificar credenciais
    usuario = models.buscar_usuario_por_email(email)
    if not usuario or not models.verificar_senha(password, usuario['password_hash']):
        return _error_response('Email ou senha inválidos.', 401)
    
    # Criar sessão
    session['user_id'] = str(usuario['_id'])
    
    # Resposta
    if _is_json_request():
        return jsonify({
            'success': True,
            'user': {
                'email': usuario['email'],
                'nome': usuario['nome'],
                'role': usuario.get('role', 'user')
            }
        }), 200
    
    flash(f'Olá, {usuario["nome"]}! Login realizado com sucesso.', 'success')
    from urllib.parse import urlparse
    next_page = request.form.get('next')
    
    # Previne Open Redirect
    if next_page:
        ref_url = urlparse(request.host_url)
        test_url = urlparse(next_page)
        if test_url.netloc and ref_url.netloc != test_url.netloc:
            next_page = None
            
    return redirect(next_page or url_for('main.index'))


@auth.route('/logout', methods=['POST'])
def logout():
    """Remove a sessão do usuário"""
    session.pop('user_id', None)
    
    if _is_json_request():
        return jsonify({'success': True, 'message': 'Logout realizado.'}), 200
    
    flash('Você saiu da sua conta.', 'info')
    return redirect(url_for('main.index'))