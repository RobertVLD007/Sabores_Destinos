from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, ConnectionFailure, ServerSelectionTimeoutError
from config import MONGO_URI
import bcrypt
import logging

logger = logging.getLogger(__name__)

# ==================== CONEXÃO LAZY ====================
_client = None
_db = None
_indices_criados = False

def get_db():
    """Conexão lazy com o MongoDB - só conecta quando precisar"""
    global _client, _db, _indices_criados
    if _db is None:
        _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        _db = _client.get_default_database()
    if not _indices_criados:
        try:
            _db.usuarios.create_index('email', unique=True)
            _db.favoritos.create_index([('user_id', 1), ('poi_id', 1)], unique=True)
            _db.favoritos.create_index('user_id')
            _db.google_places_cache.create_index('chave', unique=True)
            _db.google_places_cache.create_index('criado_em', expireAfterSeconds=604800)
            
            # Aplica os schemas de validação no banco de dados
            from app.models.schemas import apply_schemas
            apply_schemas(_db)
            
            _indices_criados = True
        except Exception as e:
            logger.warning("Não foi possível criar índices: %s", e)
    return _db

# ==================== USUÁRIOS ====================
def criar_usuario(email, password, nome):
    """Cria um novo usuário"""
    db = get_db()
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    from datetime import datetime, timezone
    doc = {
        'email': email.lower(),
        'password_hash': password_hash,
        'nome': nome,
        'avatar_url': None,
        'role': 'user',
        'created_at': datetime.now(timezone.utc),
        'updated_at': datetime.now(timezone.utc)
    }
    
    try:
        result = db.usuarios.insert_one(doc)
        return result.inserted_id
    except DuplicateKeyError:
        return None

def buscar_usuario_por_email(email):
    """Busca usuário por email"""
    db = get_db()
    email_seguro = str(email).lower()
    return db.usuarios.find_one({'email': email_seguro})

def buscar_usuario_por_id(user_id):
    """Busca usuário por ID"""
    from bson import ObjectId
    db = get_db()
    return db.usuarios.find_one({'_id': ObjectId(user_id)})

def listar_usuarios():
    """Lista todos os usuários"""
    db = get_db()
    usuarios_list = list(db.usuarios.find({}, {'password_hash': 0}))
    for u in usuarios_list:
        u['_id'] = str(u['_id'])
    return usuarios_list

def atualizar_role(user_id, nova_role):
    """Atualiza o role de um usuário"""
    from bson import ObjectId
    db = get_db()
    if nova_role not in ('user', 'admin'):
        return False
    result = db.usuarios.update_one(
        {'_id': ObjectId(user_id)},
        {'$set': {'role': nova_role}}
    )
    return result.modified_count > 0

def verificar_senha(password, password_hash):
    """Verifica senha"""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash)

# ==================== FAVORITOS ====================
def adicionar_favorito(user_id, poi_id, poi_data):
    """Adiciona favorito para um usuário"""
    from datetime import datetime, timezone
    db = get_db()
    
    doc = {
        'user_id': user_id,
        'poi_id': poi_id,
        'poi_data': {
            'nome': poi_data.get('nome'),
            'tipo': poi_data.get('tipo'),
            'cidade': poi_data.get('cidade'),
            'estado': poi_data.get('estado'),
            'latitude': poi_data.get('latitude'),
            'longitude': poi_data.get('longitude'),
            'media_preco': poi_data.get('media_preco'),
            'descricao': poi_data.get('descricao', '')
        },
        'created_at': datetime.now(timezone.utc)
    }
    
    try:
        db.favoritos.insert_one(doc)
        return True
    except DuplicateKeyError:
        return False

def remover_favorito(user_id, poi_id):
    """Remove favorito"""
    db = get_db()
    result = db.favoritos.delete_one({
        'user_id': user_id,
        'poi_id': poi_id
    })
    return result.deleted_count > 0

def listar_favoritos(user_id):
    """Lista favoritos de um usuário"""
    db = get_db()
    return list(db.favoritos.find({'user_id': user_id}))

def verificar_favorito(user_id, poi_id):
    """Verifica se um lugar é favorito"""
    db = get_db()
    return db.favoritos.find_one({'user_id': user_id, 'poi_id': poi_id}) is not None

# ==================== GOOGLE PLACES CACHE ====================
def get_google_cache(chave):
    """Busca dados cacheados do Google Places no MongoDB"""
    db = get_db()
    doc = db.google_places_cache.find_one({'chave': chave})
    if doc:
        return doc.get('dados')
    return None

def set_google_cache(chave, dados):
    """Salva dados do Google Places no cache do MongoDB com TTL de 7 dias"""
    from datetime import datetime, timezone
    db = get_db()
    doc = {
        'chave': chave,
        'dados': dados,
        'criado_em': datetime.now(timezone.utc)
    }
    # Usa upsert para atualizar o TTL se já existir
    db.google_places_cache.update_one({'chave': chave}, {'$set': doc}, upsert=True)