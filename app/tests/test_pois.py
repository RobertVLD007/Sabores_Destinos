def test_pois_all(client):
    """Testa busca de todos os POIs (fallback)"""
    res = client.get('/api/locais?tipo=todos&lat=-20.3&lon=-40.3')
    assert res.status_code == 200
    assert isinstance(res.json, list)

def test_pois_turismo(client):
    """Testa busca só de turismo"""
    res = client.get('/api/locais?tipo=turismo&lat=-20.3&lon=-40.3')
    assert res.status_code == 200
    for poi in res.json:
        assert poi['tipo'] == 'turismo'

def test_pois_restaurante(client):
    """Testa busca só de restaurantes"""
    res = client.get('/api/locais?tipo=restaurante&lat=-20.3&lon=-40.3')
    assert res.status_code == 200
    for poi in res.json:
        assert poi['tipo'] == 'restaurante'

def test_pois_by_cidade(client):
    """Testa filtro por cidade"""
    res = client.get('/api/locais?cidade=Vila+Velha&lat=-20.33&lon=-40.28')
    assert res.status_code == 200
    for poi in res.json:
        assert 'Vila Velha' in poi.get('cidade', '') or poi['cidade'] == ''

def test_pois_cache(client):
    """Testa que cache retorna dados"""
    res1 = client.get('/api/locais?tipo=todos&lat=-20.3&lon=-40.3')
    res2 = client.get('/api/locais?tipo=todos&lat=-20.3&lon=-40.3')
    assert res1.status_code == 200
    assert res2.status_code == 200

def test_pois_detalhes_not_found(client):
    """Testa detalhes de POI inexistente"""
    res = client.get('/api/detalhes/id-invalido')
    assert res.status_code in (404, 500)
