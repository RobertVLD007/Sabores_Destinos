import logging

from flask import Blueprint, render_template, request, jsonify
from app.models.models import get_db
import requests
import random
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import MAPBOX_ACCESS_TOKEN, GEMINI_API_KEY

logger = logging.getLogger(__name__)

main = Blueprint('main', __name__)

# ==================== DADOS FALLBACK DO ES ====================
FALLBACK_POIS = [
    {'nome': 'Praia da Costa', 'tipo': 'turismo', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3318, 'longitude': -40.2857, 'media_preco': 0, 'descricao': 'Praia famosa com areias douradas e orla movimentada'},
    {'nome': 'Praia de Camburi', 'tipo': 'turismo', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3038, 'longitude': -40.3056, 'media_preco': 0, 'descricao': 'Praia urbana com faixa de areia e infraestrutura completa'},
    {'nome': 'Praia de Guarapari', 'tipo': 'turismo', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6539, 'longitude': -40.5018, 'media_preco': 0, 'descricao': 'Praia badalada com areia dourada e ondas suaves'},
    {'nome': 'Praia de Sununga', 'tipo': 'turismo', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6402, 'longitude': -40.5268, 'media_preco': 0, 'descricao': 'Praia tranquila cercada por Mata Atlântica'},
    {'nome': 'Praia do Morro', 'tipo': 'turismo', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6558, 'longitude': -40.5118, 'media_preco': 0, 'descricao': 'Praia badalada próxima ao centro'},
    {'nome': 'Praia de Regência', 'tipo': 'turismo', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.2557, 'longitude': -40.4147, 'media_preco': 0, 'descricao': 'Praia deserta com nascente de água doce'},
    {'nome': 'Monumento ao Descobridor', 'tipo': 'turismo', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3327, 'longitude': -40.2927, 'media_preco': 0, 'descricao': 'Monumento icônico de 33m que simboliza o descubridor do Brasil'},
    {'nome': 'Farol de Santa Luzia', 'tipo': 'turismo', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6818, 'longitude': -40.4898, 'media_preco': 0, 'descricao': 'Farol histórico com vista panorâmica'},
    {'nome': 'Pedra da Garça', 'tipo': 'turismo', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3157, 'longitude': -40.3218, 'media_preco': 0, 'descricao': 'Ícone natural de Vitória com vista panorâmica'},
    {'nome': 'Capela de Santa Luzia', 'tipo': 'turismo', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6798, 'longitude': -40.4908, 'media_preco': 0, 'descricao': 'Capela histórica do século XVII'},
    {'nome': 'Convento de Nossa Senhora da Penha', 'tipo': 'turismo', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3435, 'longitude': -40.2829, 'media_preco': 0, 'descricao': 'Monumento religioso colonial do século XVI'},
    {'nome': 'Parque Natural de Jacarenima', 'tipo': 'turismo', 'cidade': 'Serra', 'estado': 'ES', 'latitude': -20.1289, 'longitude': -40.2198, 'media_preco': 0, 'descricao': 'Reserva de Mata Atlântica com trilhas'},
    {'nome': 'Orla de Camburi', 'tipo': 'turismo', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3045, 'longitude': -40.3068, 'media_preco': 0, 'descricao': 'Orla com ciclovia, restaurantes e lazer'},
    {'nome': 'Praça dos Descobrimentos', 'tipo': 'turismo', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3329, 'longitude': -40.2929, 'media_preco': 0, 'descricao': 'Praça histórica com vista para o monumento'},
    {'nome': 'Mata de São João', 'tipo': 'turismo', 'cidade': 'Serra', 'estado': 'ES', 'latitude': -20.1457, 'longitude': -40.2998, 'media_preco': 0, 'descricao': 'Reserva florestal com trilhas ecológicas'},
    {'nome': 'Restaurante Garra', 'tipo': 'restaurante', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3318, 'longitude': -40.2927, 'media_preco': 85, 'descricao': 'Frutos do mar com vista para o mar'},
    {'nome': 'Pedrita', 'tipo': 'restaurante', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3157, 'longitude': -40.3238, 'media_preco': 65, 'descricao': 'Culinária capixaba sofisticada'},
    {'nome': 'Bar da Lora', 'tipo': 'restaurante', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3247, 'longitude': -40.2738, 'media_preco': 55, 'descricao': 'Petiscos e cerveja gelada'},
    {'nome': 'Sabor do Mar', 'tipo': 'restaurante', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6539, 'longitude': -40.5018, 'media_preco': 75, 'descricao': 'Frutos do mar frescos'},
    {'nome': 'Cantinho do PEIXE', 'tipo': 'restaurante', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3028, 'longitude': -40.3048, 'media_preco': 70, 'descricao': 'Peixe fresco na brasa'},
    {'nome': 'Dom Alessandro', 'tipo': 'restaurante', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3378, 'longitude': -40.2857, 'media_preco': 90, 'descricao': 'Culinária italiana com massas caseiras'},
    {'nome': 'Tropical Restaurante', 'tipo': 'restaurante', 'cidade': 'Guarapari', 'estado': 'ES', 'latitude': -20.6518, 'longitude': -40.4998, 'media_preco': 60, 'descricao': 'Buffet por quilo com variedade'},
    {'nome': 'Casa de Maria', 'tipo': 'restaurante', 'cidade': 'Serra', 'estado': 'ES', 'latitude': -20.1457, 'longitude': -40.1728, 'media_preco': 45, 'descricao': 'Culinária caseira'},
    {'nome': 'Restaurante do Porto', 'tipo': 'restaurante', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3398, 'longitude': -40.2789, 'media_preco': 80, 'descricao': 'Frutos do mar com vista portuária'},
    {'nome': 'Sabores da Terra', 'tipo': 'restaurante', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3189, 'longitude': -40.3257, 'media_preco': 55, 'descricao': 'Culinária local e regionais'},
    {'nome': 'Espaço Gourmet', 'tipo': 'restaurante', 'cidade': 'Vitória', 'estado': 'ES', 'latitude': -20.3078, 'longitude': -40.3098, 'media_preco': 95, 'descricao': 'Alta gastronomia'},
    {'nome': 'Pizzaria Napoli', 'tipo': 'restaurante', 'cidade': 'Vila Velha', 'estado': 'ES', 'latitude': -20.3347, 'longitude': -40.2889, 'media_preco': 50, 'descricao': 'Pizzas artesanais'},
]

# ==================== CACHE DE POIS ====================
_pois_cache = {}
_pois_cache_lock = threading.Lock()
CACHE_TTL = 3600

def _cache_key(tipo, cidade, lat, lon):
    return f"{tipo}|{cidade}|{round(float(lat), 2)}|{round(float(lon), 2)}"

def _cache_get(key):
    with _pois_cache_lock:
        entry = _pois_cache.get(key)
        if entry and (time.time() - entry['time']) < CACHE_TTL:
            return entry['data']
        return None

def _cache_set(key, data):
    with _pois_cache_lock:
        _pois_cache[key] = {'data': data, 'time': time.time()}

# ==================== RATE LIMITER CASEIRO ====================
_rate_limits = {}
_rate_limits_lock = threading.Lock()

def rate_limit(max_requests, window_seconds):
    """Decorator para limitar requisições por IP e endpoint"""
    def decorator(f):
        import functools
        @functools.wraps(f)
        def wrapped(*args, **kwargs):
            from flask import request, abort
            # Respeita proxies (Cloudflare, Nginx, etc) evitando bloquear todos num só IP
            ip = request.headers.get('X-Forwarded-For', request.remote_addr).split(',')[0].strip() or 'unknown'
            endpoint = request.endpoint or f.__name__
            key = f"{ip}:{endpoint}"
            
            with _rate_limits_lock:
                now = time.time()
                if key not in _rate_limits:
                    _rate_limits[key] = []
                # Limpa timestamps antigos
                _rate_limits[key] = [t for t in _rate_limits[key] if now - t < window_seconds]
                # Verifica limite
                if len(_rate_limits[key]) >= max_requests:
                    abort(429, description="Muitas requisições. Aguarde um momento.")
                _rate_limits[key].append(now)
                
            return f(*args, **kwargs)
        return wrapped
    return decorator

def _geocode_cidade(cidade):
    if not cidade:
        return -40.3, -20.3
    url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{cidade}.json"
    params = {'access_token': MAPBOX_ACCESS_TOKEN, 'country': 'BR', 'limit': 1}
    try:
        resp = requests.get(url, params=params, timeout=5).json()
        if resp.get('features'):
            coords = resp['features'][0]['center']
            return coords[0], coords[1] # lon, lat
    except:
        pass
    return -40.3, -20.3

def _buscar_categoria(cat, lon, lat):
    """Busca no Mapbox e enriquece com Google Places em paralelo"""
    min_lon = float(lon) - 0.096
    max_lon = float(lon) + 0.096
    min_lat = float(lat) - 0.090
    max_lat = float(lat) + 0.090
    
    url = f"https://api.mapbox.com/search/searchbox/v1/category/{cat}"
    params = {
        'access_token': MAPBOX_ACCESS_TOKEN,
        'proximity': f'{lon},{lat}',
        'bbox': f'{min_lon},{min_lat},{max_lon},{max_lat}',
        'limit': '10',
        'country': 'BR',
        'language': 'pt'
    }
    
    from app.services.google_places import enriquecer_local
    from concurrent.futures import ThreadPoolExecutor, as_completed
    
    results = []
    try:
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            features = data.get('features', [])
            
            # Função auxiliar para processar 1 feature (para rodar em threads)
            def processar_feature(feature_with_idx):
                idx, feature = feature_with_idx
                props = feature.get('properties', {})
                coords = props.get('coordinates', {})
                context = props.get('context', {})
                place_name = context.get('place', {}).get('name', '')
                region_name = context.get('region', {}).get('name', '')

                if coords.get('latitude') and coords.get('longitude'):
                    poi_type = 'turismo' if 'tourism' in cat else 'restaurante'
                    nome = props.get('name', '')
                    plat = coords.get('latitude')
                    plon = coords.get('longitude')
                    
                    # ENRIQUECIMENTO: Top 3 forçam API, os demais são Lazy (ou vem do MongoDB grátis)
                    force_api = (idx < 3)
                    enrich_data = enriquecer_local(nome, plat, plon, force_api=force_api)
                    
                    # Preço: Usa o do Google, se não tiver cai pro random
                    preco_str = enrich_data.get('preco_str', '')
                    if not preco_str and poi_type == 'restaurante':
                        preco_str = f"R$ {random.randint(40, 150)}"
                        
                    return {
                        'id': props.get('mapbox_id', ''),
                        'nome': nome,
                        'tipo': poi_type,
                        'cidade': place_name or region_name,
                        'estado': region_name,
                        'latitude': plat,
                        'longitude': plon,
                        'media_preco': preco_str,
                        'descricao': enrich_data.get('descricao', ''),
                        'fotos': enrich_data.get('fotos', []),
                        'rating': enrich_data.get('rating')
                    }
                return None
                
            # Dispara requisições ao Google em paralelo para não travar a UI
            with ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(processar_feature, f_idx) for f_idx in enumerate(features)]
                for future in as_completed(futures):
                    res = future.result()
                    if res:
                        results.append(res)
                        
    except Exception as e:
        logger.error("Erro ao buscar categoria %s: %s", cat, e)
    return results

from flask import session, flash, redirect, url_for
from app.models import models

# ==================== ROTAS ====================

@main.route('/', methods=['GET'])
def index():
    tipo = request.args.get('tipo', 'todos')
    cidade = request.args.get('cidade', '')
    
    lon, lat = _geocode_cidade(cidade)
    
    # Check cache
    cache_key = _cache_key(tipo, cidade, lat, lon)
    cached = _cache_get(cache_key)
    if cached is not None:
        locais = cached
    else:
        # Build categories grouped to reduce API calls
        categorias = []
        if tipo in ['todos', 'restaurante']:
            categorias.append('restaurant,food_and_drink')
        if tipo in ['todos', 'turismo']:
            categorias.append('tourism,museum,park,landmark,art_gallery,beach,outdoors')
        
        # Parallelize Mapbox calls (now only 1 or 2 calls instead of 9)
        results = []
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = {executor.submit(_buscar_categoria, cat, lon, lat): cat for cat in categorias}
            for future in as_completed(futures):
                results.extend(future.result())
        
        # De-duplicate by id
        seen = set()
        results_dedup = []
        for r in results:
            rid = r.get('id') or r.get('nome')
            if rid and rid not in seen:
                seen.add(rid)
                results_dedup.append(r)
        
        locais = results_dedup
        _cache_set(cache_key, locais)
        
    # Verificar favoritos do usuário logado
    favoritos_ids = set()
    if 'user_id' in session:
        user_favs = models.listar_favoritos(session['user_id'])
        favoritos_ids = {str(f['poi_id']) for f in user_favs}

    return render_template('index.html', locais=locais, favoritos_ids=favoritos_ids, current_tipo=tipo, current_cidade=cidade)

@main.route('/api/suggest')
def suggest_cidade():
    q = request.args.get('q', '').strip()
    if not q or len(q) < 2:
        return jsonify([])
    
    url = f"https://api.mapbox.com/geocoding/v5/mapbox.places/{q}.json"
    params = {
        'access_token': MAPBOX_ACCESS_TOKEN,
        'country': 'BR',
        'types': 'place,region',
        'limit': 5,
        'language': 'pt'
    }
    try:
        resp = requests.get(url, params=params, timeout=3)
        if resp.status_code == 200:
            features = resp.json().get('features', [])
            suggestions = []
            for f in features:
                place_name = f.get('text', '')
                context = f.get('context', [])
                state = ''
                for c in context:
                    if 'region' in c.get('id', ''):
                        state = c.get('text', '')
                        break
                if place_name:
                    suggestions.append({'cidade': place_name, 'estado': state or 'Brasil'})
            return jsonify(suggestions)
    except Exception as e:
        logger.warning("Erro no autocomplete de cidades: %s", e)
    return jsonify([])

@main.route('/api/locais')
@rate_limit(max_requests=20, window_seconds=60)
def api_locais():
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    tipo = request.args.get('tipo', 'todos')
    
    if not lat or not lon:
        return jsonify([])
        
    cache_key = _cache_key(tipo, 'map_move', lat, lon)
    cached = _cache_get(cache_key)
    if cached is not None:
        return jsonify(cached)
        
    categorias = []
    if tipo in ['todos', 'restaurante']:
        categorias.append('restaurant,food_and_drink')
    if tipo in ['todos', 'turismo']:
        categorias.append('tourism,museum,park,landmark,art_gallery,beach,outdoors')
        
    results = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(_buscar_categoria, cat, lon, lat): cat for cat in categorias}
        for future in as_completed(futures):
            results.extend(future.result())
            
    seen = set()
    results_dedup = []
    for r in results:
        rid = r.get('id') or r.get('nome')
        if rid and rid not in seen:
            seen.add(rid)
            results_dedup.append(r)
            
    _cache_set(cache_key, results_dedup)
    return jsonify(results_dedup)

@main.route('/api/detalhes/<poi_id>')
def get_poi_detalhes(poi_id):
    url = f"https://api.mapbox.com/search/searchbox/v1/place/{poi_id}"
    params = {'access_token': MAPBOX_ACCESS_TOKEN, 'language': 'pt'}
    try:
        resp = requests.get(url, params=params, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            return jsonify(data)
        return jsonify({'error': 'POI não encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main.route('/health')
def health():
    return jsonify({'status': 'ok', 'message': 'Sabores & Destinos API'})

# ==================== CHATBOT ====================
CHATBOT_SYSTEM_PROMPT = """Você é o Guia de Viagem Virtual do projeto "Sabores & Destinos", focado no estado do Espírito Santo, Brasil.

Sua personalidade:
- Amiga, entusiasmada e útil
- Conhece bem os pontos turísticos, praias e restaurantes do ES
- Dá dicas de viagem, horários, custos e melhores locais para visitar
- Pode sugerir lugares para adicionar aos favoritos do usuário
- Responde em português brasileiro de forma natural

Informações úteis que você conhece:
- Principais praias: Praia da Costa (Vila Velha), Camburi (Vitória), Guarapari (águas mornas),praias de Aracruz
- Pontos turísticos: Monumento ao Descobridor, Pedra da Garça, Farol de Santa Luzia, Convento da Penha
- Restaurantes: Garra, Pedrita, Bar da Lora, Sabor do Mar
- Melhores horários para praias: manhã (7h-11h) e tarde (14h-17h)
- Dicas: evite janeiro/fevereiro (alta temporada), segunda-feiras usually mais vazias

Quando o usuário perguntarr sobre lugares, você pode sugerir e ajudar a adicionar aos favoritos."""

@main.route('/chatbot', methods=['POST'])
@rate_limit(max_requests=10, window_seconds=60)
def chat_completions():
    user_message = request.form.get('message', '').strip()
    
    if not user_message:
        flash('Mensagem vazia', 'error')
        return redirect(request.referrer or url_for('main.index'))
    
    if 'chat_history' not in session:
        session['chat_history'] = []
        
    chat_history = session['chat_history']
    chat_history.append({'role': 'user', 'content': user_message})
    
    # Converte o histórico para o formato exato exigido pelo Google Gemini
    contents = []
    for msg in chat_history[-5:]:
        # O Gemini aceita os papéis 'user' ou 'model'
        role = 'model' if msg['role'] in ['assistant', 'bot'] else 'user'
        contents.append({
            'role': role,
            'parts': [{'text': str(msg['content'])}]
        })
    
    payload = {
        'contents': contents,
        'systemInstruction': {
            'parts': [{'text': CHATBOT_SYSTEM_PROMPT}]
        }
    }
    
    headers = {
        'Content-Type': 'application/json',
    }
    
    try:
        url = f'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}'
        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code != 200:
            logger.error("Gemini API error: %d - %s", response.status_code, response.text)
            reply = 'Desculpe, a inteligência artificial do Google está indisponível no momento.'
        else:
            result = response.json()
            try:
                reply = result['candidates'][0]['content']['parts'][0]['text']
            except (KeyError, IndexError):
                logger.warning("Gemini formato inesperado: %s", result)
                reply = 'Desculpe, não consegui entender a resposta gerada.'
                
    except Exception as e:
        logger.error("Erro no chatbot: %s", e, exc_info=True)
        reply = 'Desculpe, ocorreu um erro de conexão.'
        
    chat_history.append({'role': 'bot', 'content': reply})
    session['chat_history'] = chat_history
    session.modified = True
    
    # Adicionamos uma flag na sessão para o template saber que o chat deve ficar aberto
    session['chatbot_open'] = True
    
    # Add to main imports
    from urllib.parse import urlparse
    
    referrer = request.referrer or url_for('main.index')
    ref_url = urlparse(request.host_url)
    test_url = urlparse(referrer)
    if test_url.netloc and ref_url.netloc != test_url.netloc:
        referrer = url_for('main.index')
        
    return redirect(referrer)

@main.route('/chatbot/clear', methods=['POST'])
def clear_chat():
    session.pop('chat_history', None)
    session['chatbot_open'] = False
    return redirect(request.referrer or url_for('main.index'))

@main.route('/chatbot/toggle', methods=['POST'])
def toggle_chat():
    session['chatbot_open'] = not session.get('chatbot_open', False)
    return redirect(request.referrer or url_for('main.index'))

@main.route('/api/enriquecer')
def api_enriquecer():
    """Endpoint para Lazy Loading: enriquece 1 local sob demanda forçando API se não tiver no cache"""
    nome = request.args.get('nome')
    lat = request.args.get('lat')
    lon = request.args.get('lon')
    
    if not (nome and lat and lon):
        return jsonify({})
        
    from app.services.google_places import enriquecer_local
    data = enriquecer_local(nome, float(lat), float(lon), force_api=True)
    return jsonify(data)

# Also export auth and favoritos
from app.routes.auth import auth
from app.routes.favoritos import favoritos_bp

__all__ = ['main', 'auth', 'favoritos_bp', 'FALLBACK_POIS']