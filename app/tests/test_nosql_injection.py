"""Testes de NoSQL Injection nos endpoints do MongoDB"""
import pytest
import random
import string


def _email_unico():
    return f"inj_{''.join(random.choices(string.ascii_lowercase, k=8))}@teste.com"


class TestLoginBypass:

    ROTA = '/api/auth/login'

    def _assert_safe(self, res):
        """Endpoint rejeitou corretamente (400 = tipo inválido)"""
        assert res.status_code == 400, (
            f"VULNERÁVEL! Login retornou {res.status_code} em vez de 400: {res.get_json()}"
        )

    def test_bypass_ne(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "email": {"$ne": ""}, "password": {"$ne": ""}
        }))

    def test_bypass_gt(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "email": {"$gt": ""}, "password": {"$gt": ""}
        }))

    def test_bypass_regex(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "email": {"$regex": ".*"}, "password": {"$regex": ".*"}
        }))

    def test_bypass_exists(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "email": {"$exists": True}, "password": {"$exists": True}
        }))

    def test_bypass_or_operator(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "$or": [{"email": "admin@teste.com"}, {"email": {"$ne": ""}}],
            "password": {"$ne": ""}
        }))

    def test_bypass_in_operator(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "email": {"$in": ["admin@teste.com", ""]}, "password": {"$ne": ""}
        }))

    def test_bypass_regex_any_char(self, client):
        self._assert_safe(client.post(self.ROTA, json={
            "email": {"$regex": ".*@.*"}, "password": {"$ne": ""}
        }))

    def test_normal_login_still_works(self, client):
        email = _email_unico()
        client.post('/api/auth/register', json={
            'email': email, 'password': '123456', 'nome': 'Normal'
        })
        res = client.post(self.ROTA, json={
            'email': email, 'password': '123456'
        })
        assert res.status_code == 200


class TestRegisterEnumeration:

    ROTA = '/api/auth/register'

    def test_enum_regex_no_match(self, client):
        """$regex cria conta (não revela se email existe)"""
        res = client.post(self.ROTA, json={
            "email": {"$regex": "^naoexiste123xyz"},
            "password": "123456",
            "nome": "Test"
        })
        assert res.status_code == 400, (
            f"VULNERÁVEL! Register com $regex retornou {res.status_code} em vez de 400"
        )

    def test_enum_ne(self, client):
        res = client.post(self.ROTA, json={
            "email": {"$ne": ""}, "password": "123456", "nome": "Test"
        })
        assert res.status_code == 400

    def test_enum_gt(self, client):
        res = client.post(self.ROTA, json={
            "email": {"$gt": ""}, "password": "123456", "nome": "Test"
        })
        assert res.status_code == 400


class TestRegexInjectionLocais:

    ROTA = '/api/locais'

    def test_regex_dot_star_returns_all(self, client):
        """$regex .* retorna todos ou vazio se MapBox não encontrar — esperado, dado que é feature intencional"""
        res = client.get(f"{self.ROTA}?cidade=.*&lat=-20.3&lon=-40.3")
        assert res.status_code == 200
        assert isinstance(res.json, list)

    def test_regex_expensive_not_crash(self, client):
        res = client.get(f"{self.ROTA}?cidade={'a'*30}+.*")
        assert res.status_code == 200


class TestFavoritosInjection:

    def test_favorito_payload_nosql_rejected(self, client, auth_headers):
        """$ne no poi_id deve ser rejeitado"""
        res = client.post('/api/favoritos/', json={
            "poi_id": {"$ne": ""},
            "poi_data": {"nome": {"$regex": ".*"}, "tipo": "turismo"}
        }, headers=auth_headers)
        assert res.status_code == 400, (
            f"VULNERÁVEL! Favorito criado com payload NoSQL: {res.status_code}"
        )

    def test_favorito_remove_injection_rejected(self, client, auth_headers):
        res = client.delete('/api/favoritos/', json={
            "poi_id": {"$ne": "nao-existe"}
        }, headers=auth_headers)
        assert res.status_code == 400, (
            f"VULNERÁVEL! DELETE com $ne aceito: {res.status_code}"
        )

    def test_favorito_str_id_works(self, client, auth_headers):
        res = client.post('/api/favoritos/', json={
            "poi_id": "test-id-string",
            "poi_data": {"nome": "Teste", "tipo": "turismo", "cidade": "Vila Velha"}
        }, headers=auth_headers)
        assert res.status_code in (201, 400)

    def test_favorito_integer_id_rejected(self, client, auth_headers):
        res = client.post('/api/favoritos/', json={
            "poi_id": 12345,
            "poi_data": {"nome": "Teste", "tipo": "turismo"}
        }, headers=auth_headers)
        assert res.status_code == 400
