import pytest
from app import create_app


@pytest.fixture
def app():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    return app

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    """Registra um usuário de teste e retorna headers de sessão autenticada.
    
    Usa session-based auth (compatível com login_required decorator).
    O client do Flask mantém a sessão entre requests automaticamente.
    """
    email = 'teste@teste.com'
    # Registrar (ou ignorar se já existe)
    client.post('/api/auth/register', json={
        'email': email,
        'password': '123456',
        'nome': 'Teste'
    })
    # Fazer login para garantir sessão ativa
    client.post('/api/auth/login', json={
        'email': email,
        'password': '123456'
    })
    # Flask test client mantém cookies/sessão automaticamente
    # Não precisa de headers — a sessão está no cookie jar do client
    return {}

@pytest.fixture
def admin_headers(client):
    """Cria/obtém um admin com sessão autenticada."""
    email = 'admin@teste.com'
    client.post('/api/auth/register', json={
        'email': email,
        'password': '123456',
        'nome': 'Admin'
    })
    client.post('/api/auth/login', json={
        'email': email,
        'password': '123456'
    })

    from app.models import models
    user = models.buscar_usuario_por_email(email)
    if user:
        models.atualizar_role(str(user['_id']), 'admin')

    return {}
