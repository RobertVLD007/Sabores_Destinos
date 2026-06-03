import pytest
import os
import sys

# Corrige imports do app (já que o projeto não foi instalado como package)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from app import create_app
from app.models import models

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_client() as client:
        yield client

def test_login_nosql_injection(client):
    """
    Testa se a aplicação é vulnerável a NoSQL Injection no login.
    Envia um dict MongoDB operator ($ne) no lugar do email.
    """
    payload = {
        "email": {"$ne": None}, 
        "password": "senha_qualquer"
    }
    
    response = client.post(
        '/api/auth/login', 
        json=payload
    )
    
    # 400 = Validação rejeitou o payload; 401 = Usuário não encontrado
    assert response.status_code in [400, 401, 415]
    assert b"sucesso" not in response.data.lower()

def test_logout_csrf_protection(client):
    """
    Testa se o endpoint de logout rejeita métodos GET para previnir CSRF.
    """
    response = client.get('/api/auth/logout')
    
    # Como deveria aceitar apenas POST, um GET deve retornar 405 Method Not Allowed
    assert response.status_code == 405

def test_open_redirect_mitigation(client):
    """
    Garante que o parâmetro 'next' não aceita URLs externas, 
    prevenindo ataques de Open Redirect (Phishing).
    """
    payload = {
        "email": "teste@teste.com",
        "password": "senha",
        "next": "http://site-malicioso.com/phishing"
    }
    
    response = client.post(
        '/api/auth/login', 
        data=payload,
        follow_redirects=False
    )
    
    assert response.status_code == 302
    assert "site-malicioso.com" not in response.headers.get("Location", "")
