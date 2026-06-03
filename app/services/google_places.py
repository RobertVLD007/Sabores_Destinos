import os
import requests
import logging
from config import GEMINI_API_KEY # Isso força o config.py a rodar e carregar o .env antes de tudo

logger = logging.getLogger(__name__)

BASE_URL = 'https://places.googleapis.com/v1/places'

# [CORREÇÃO 4] Redução de Custos: Removemos editorialSummary (Preferred). 
# Mantivemos apenas Basic e campos essenciais.
FIELD_MASK = ','.join([
    'places.displayName',
    'places.priceLevel',
    'places.photos',
    'places.editorialSummary',
    'places.rating',
])

def _headers() -> dict:
    return {
        'Content-Type': 'application/json',
        'X-Goog-Api-Key': os.environ.get('GOOGLE_PLACES_API_KEY', ''),
        'X-Goog-FieldMask': FIELD_MASK,
    }

def enriquecer_local(nome_local: str, lat: float, lon: float, force_api: bool = False) -> dict:
    """
    Busca metadados enriquecidos no Google Places (New) a partir do nome e coordenada.
    Se estiver no MongoDB cache, retorna imediatamente e de graça.
    Se não estiver e force_api=False, retorna dicionário vazio (para Lazy Loading no frontend).
    Retorna foto, descrição e preço.
    """
    api_key = os.environ.get('GOOGLE_PLACES_API_KEY', '')
    if not api_key:
        return {}

    from app.models.models import get_google_cache, set_google_cache
    chave_cache = f"{nome_local}|{round(float(lat), 2)}|{round(float(lon), 2)}"
    
    cached = get_google_cache(chave_cache)
    if cached:
        return cached
        
    if not force_api:
        return {}

    url = f'{BASE_URL}:searchText'
    payload = {
        'textQuery': nome_local,
        'locationBias': {
            'circle': {
                'center': {'latitude': lat, 'longitude': lon},
                'radius': 200.0, # Raio apertado para garantir que é o local exato
            }
        },
        'maxResultCount': 1,
    }

    try:
        resp = requests.post(url, json=payload, headers=_headers(), timeout=5)
        if resp.status_code != 200:
            return {}
            
        data = resp.json()
        places = data.get('places', [])
        
        if not places:
            return {}
            
        place = places[0]
        
        # Lida com descrição (Exclusivamente Editorial Summary)
        descricao = place.get('editorialSummary', {}).get('text')
        descricao_str = f"\"{descricao}\"" if descricao else ''
        
        # Lida com Fotos (Gerando a URL final em JPEG exigida)
        fotos_urls = []
        for f in place.get('photos', [])[:1]:
            nome_foto = f.get('name')
            if nome_foto:
                url_jpeg = f"https://places.googleapis.com/v1/{nome_foto}/media?maxHeightPx=400&maxWidthPx=400&key={api_key}"
                fotos_urls.append(url_jpeg)
        
        # Preço
        preco_map = {
            'PRICE_LEVEL_FREE': 'Grátis',
            'PRICE_LEVEL_INEXPENSIVE': 'Barato',
            'PRICE_LEVEL_MODERATE': 'Moderado',
            'PRICE_LEVEL_EXPENSIVE': 'Caro',
            'PRICE_LEVEL_VERY_EXPENSIVE': 'Muito Caro',
        }
        nivel_preco = place.get('priceLevel', 'PRICE_LEVEL_UNSPECIFIED')
        
        resultado = {
            'descricao': descricao_str,
            'fotos': fotos_urls,
            'preco_str': preco_map.get(nivel_preco, ''),
            'rating': place.get('rating')
        }
        
        # Salva no cache do MongoDB para os próximos 7 dias
        set_google_cache(chave_cache, resultado)
        
        return resultado

    except Exception as e:
        logger.error('Erro ao enriquecer local (%s): %s', nome_local, e)
        return {}
