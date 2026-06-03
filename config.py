import os
from pathlib import Path
from dotenv import load_dotenv

# ==================== CARREGAMENTO DE AMBIENTE ====================
# Detecta FLASK_ENV e carrega o .env correspondente.
# Fallback: carrega .env padrão se o arquivo específico não existir.

_base_dir = Path(__file__).parent
_env = os.environ.get('FLASK_ENV', 'development')

_env_map = {
    'development': '.env.dev',
    'production': '.env.prod',
    'testing': '.env.test',
}

_target_file = _base_dir / _env_map.get(_env, '.env')

if _target_file.exists():
    load_dotenv(_target_file)
else:
    # Fallback para .env (backward compatible)
    load_dotenv(_base_dir / '.env')

# ==================== VARIÁVEIS EXPORTADAS ====================
# Mesmas variáveis de antes — nenhum módulo que importa config precisa mudar.

MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/sabores_destinos')
MAPBOX_ACCESS_TOKEN = os.environ.get('MAPBOX_ACCESS_TOKEN', '')
JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', '')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')