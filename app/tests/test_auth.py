import time

EMAIL_NOVO = f'novo_{int(time.time())}@teste.com'

def test_health(client):
    res = client.get('/health')
    assert res.status_code == 200
    assert res.json['status'] == 'ok'

def test_register(client):
    res = client.post('/api/auth/register', json={
        'email': EMAIL_NOVO,
        'password': '123456',
        'nome': 'Novo Usuário'
    })
    assert res.status_code == 201
    assert res.json['success'] is True
    assert res.json['user']['email'] == EMAIL_NOVO

def test_register_missing_fields(client):
    res = client.post('/api/auth/register', json={'email': 'sem@senha.com'})
    assert res.status_code == 400

def test_register_duplicate(client):
    res = client.post('/api/auth/register', json={
        'email': EMAIL_NOVO,
        'password': '123456',
        'nome': 'Duplicado'
    })
    assert res.status_code == 400
    assert 'Email já cadastrado' in res.json['error']

def test_login(client):
    res = client.post('/api/auth/login', json={
        'email': EMAIL_NOVO,
        'password': '123456'
    })
    assert res.status_code == 200
    assert res.json['success'] is True

def test_login_invalid_password(client):
    res = client.post('/api/auth/login', json={
        'email': EMAIL_NOVO,
        'password': 'senha_errada'
    })
    assert res.status_code == 401

def test_login_invalid_email(client):
    res = client.post('/api/auth/login', json={
        'email': 'naoexiste@teste.com',
        'password': '123456'
    })
    assert res.status_code == 401



def test_logout(client, auth_headers):
    # Add application/json content type so _is_json_request passes in the new structure
    headers = auth_headers.copy()
    headers['Content-Type'] = 'application/json'
    res = client.post('/api/auth/logout', headers=headers, json={})
    assert res.status_code == 200
    assert res.json['success'] is True
