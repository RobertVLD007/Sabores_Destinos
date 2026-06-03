"""Load test para Sabores & Destinos"""
from locust import HttpUser, task, between, tag
import random

CIDADES = ['Vila Velha', 'Vitória', 'Guarapari', 'Serra', '']
TIPOS = ['todos', 'turismo', 'restaurante']
EMAILS = []


class SaboresDestinosUser(HttpUser):
    wait_time = between(0.5, 2.5)

    def on_start(self):
        n = random.randint(10000, 99999)
        self.email = f"load_{n}@teste.com"
        self.token = None
        self.headers = {}

    @tag('health')
    @task(2)
    def health(self):
        self.client.get('/health')

    @tag('register')
    @task(1)
    def register(self):
        n = random.randint(100000, 999999)
        email = f"perf_{n}@teste.com"
        with self.client.post('/api/auth/register', json={
            'email': email,
            'password': '123456',
            'nome': 'Perf Test'
        }, catch_response=True) as resp:
            if resp.status_code == 201:
                resp.success()
            elif resp.status_code == 400:
                resp.success()

    @tag('pois')
    @task(5)
    def pois_all(self):
        cidade = random.choice(CIDADES)
        tipo = random.choice(TIPOS)
        lat = round(random.uniform(-20.5, -20.0), 2)
        lon = round(random.uniform(-40.5, -40.0), 2)
        self.client.get(f'/api/pois?tipo={tipo}&cidade={cidade}&lat={lat}&lon={lon}')

    @tag('login')
    @task(2)
    def login_flow(self):
        n = random.randint(1000000, 9999999)
        email = f"flow_{n}@teste.com"
        self.client.post('/api/auth/register', json={
            'email': email, 'password': '123456', 'nome': 'Flow'
        })
        with self.client.post('/api/auth/login', json={
            'email': email, 'password': '123456'
        }, catch_response=True) as resp:
            if resp.status_code == 200:
                self.token = resp.json()['token']
                self.headers = {'Authorization': f'Bearer {self.token}'}
                resp.success()

    @tag('me')
    @task(2)
    def me(self):
        if self.headers:
            self.client.get('/api/auth/me', headers=self.headers)

    @tag('favoritos')
    @task(2)
    def favoritos(self):
        if not self.headers:
            return
        n = random.randint(1, 1000)
        poi_id = f"load-test-{n}"
        with self.client.post('/api/favoritos/', json={
            'poi_id': poi_id,
            'poi_data': {'nome': 'Load Test POI', 'tipo': 'turismo'}
        }, headers=self.headers, catch_response=True) as resp:
            if resp.status_code in (201, 400):
                resp.success()
