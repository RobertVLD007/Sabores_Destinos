import pytest
from flask import Flask

def test_api_google_locais_missing_params(client):
    """Garante que a rota devolve 400 se lat/lon não forem enviados ou forem inválidos"""
    res = client.get('/api/google/locais')
    assert res.status_code == 400
    assert 'error' in res.json
    
    res_invalid = client.get('/api/google/locais?lat=abc&lon=xyz')
    assert res_invalid.status_code == 400

def test_api_google_foto_proxy_missing_key(client, monkeypatch):
    """Testa se a rota proxy de foto devolve erro 500 caso a API KEY não exista"""
    monkeypatch.delenv('GOOGLE_PLACES_API_KEY', raising=False)
    
    res = client.get('/api/google/foto/places/123/photos/456')
    assert res.status_code == 500
    assert 'Configuração indisponível' in res.json['error']
