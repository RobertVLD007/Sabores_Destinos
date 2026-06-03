POI_ID = 'test-poi-123'
POI_TESTE = {
    'poi_id': POI_ID,
    'poi_data': {
        'nome': 'Praia Teste',
        'tipo': 'turismo',
        'cidade': 'Vila Velha',
        'estado': 'ES',
        'latitude': -20.33,
        'longitude': -40.28,
        'media_preco': 0,
        'descricao': 'Praia de teste'
    }
}

def _clean(client, auth_headers):
    """Remove favorito de teste se existir"""
    client.delete('/api/favoritos/', json={'poi_id': POI_ID}, headers=auth_headers)


def test_list_favoritos_empty(client, auth_headers):
    _clean(client, auth_headers)
    headers = auth_headers.copy()
    headers['Content-Type'] = 'application/json'
    res = client.get('/api/favoritos/', headers=headers)
    assert res.status_code == 200
    assert isinstance(res.json['favoritos'], list)

def test_add_favorito(client, auth_headers):
    _clean(client, auth_headers)
    res = client.post('/api/favoritos/', json=POI_TESTE, headers=auth_headers)
    assert res.status_code == 201
    assert res.json['success'] is True

def test_add_duplicate(client, auth_headers):
    res = client.post('/api/favoritos/', json=POI_TESTE, headers=auth_headers)
    assert res.status_code == 400
    assert 'já está nos favoritos' in res.json['error']

def test_list_favoritos(client, auth_headers):
    headers = auth_headers.copy()
    headers['Content-Type'] = 'application/json'
    res = client.get('/api/favoritos/', headers=headers)
    assert res.status_code == 200
    ids = [f['id'] for f in res.json['favoritos']]
    assert POI_ID in ids

def test_check_favorito(client, auth_headers):
    res = client.get(f'/api/favoritos/{POI_ID}', headers=auth_headers)
    assert res.status_code == 200
    assert res.json['is_favorite'] is True

def test_remove_favorito(client, auth_headers):
    res = client.delete('/api/favoritos/', json={'poi_id': POI_ID}, headers=auth_headers)
    assert res.status_code == 200
    assert res.json['success'] is True

def test_removed_check(client, auth_headers):
    res = client.get(f'/api/favoritos/{POI_ID}', headers=auth_headers)
    assert res.json['is_favorite'] is False

def test_remove_nonexistent(client, auth_headers):
    res = client.delete('/api/favoritos/', json={'poi_id': 'nao-existe'}, headers=auth_headers)
    assert res.status_code == 404
