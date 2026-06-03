"""
app/models/schemas.py — Definição formal dos schemas das entidades MongoDB.

Define os JSON Schemas usados para:
1. Validação no MongoDB (server-side via collMod/createCollection)
2. Documentação das entidades de dados
3. Referência de modelagem

Entidades:
- Usuario: perfil de usuário com autenticação
- Favorito: POI salvo por um usuário
"""

# ==================== SCHEMAS JSON (MongoDB Validation) ====================

USUARIO_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["email", "password_hash", "nome", "role", "created_at"],
        "properties": {
            "email": {
                "bsonType": "string",
                "description": "Email do usuário (único, indexado)"
            },
            "password_hash": {
                "bsonType": "binData",
                "description": "Hash bcrypt da senha"
            },
            "nome": {
                "bsonType": "string",
                "description": "Nome do usuário (1-100 chars)"
            },
            "avatar_url": {
                "bsonType": ["string", "null"],
                "description": "URL do avatar (opcional)"
            },
            "role": {
                "bsonType": "string",
                "enum": ["user", "admin"],
                "description": "Papel do usuário no sistema"
            },
            "created_at": {
                "bsonType": "date",
                "description": "Data de criação (UTC)"
            },
            "updated_at": {
                "bsonType": "date",
                "description": "Data da última atualização (UTC)"
            }
        }
    }
}

FAVORITO_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["user_id", "poi_id", "created_at"],
        "properties": {
            "user_id": {
                "bsonType": "string",
                "description": "ID do usuário que favoritou"
            },
            "poi_id": {
                "bsonType": "string",
                "description": "ID do ponto de interesse"
            },
            "poi_data": {
                "bsonType": "object",
                "description": "Dados do POI (snapshot no momento de favoritar)",
                "properties": {
                    "nome": {
                        "bsonType": ["string", "null"],
                        "description": "Nome do local"
                    },
                    "tipo": {
                        "bsonType": ["string", "null"],
                        "description": "Tipo: turismo ou restaurante"
                    },
                    "cidade": {
                        "bsonType": ["string", "null"],
                        "description": "Cidade do local"
                    },
                    "estado": {
                        "bsonType": ["string", "null"],
                        "description": "Estado (ex: ES)"
                    },
                    "latitude": {
                        "bsonType": ["double", "string", "null"],
                        "description": "Latitude geográfica"
                    },
                    "longitude": {
                        "bsonType": ["double", "string", "null"],
                        "description": "Longitude geográfica"
                    },
                    "media_preco": {
                        "bsonType": ["double", "int", "string", "null"],
                        "description": "Preço médio em reais"
                    },
                    "descricao": {
                        "bsonType": ["string", "null"],
                        "description": "Descrição do local"
                    }
                }
            },
            "created_at": {
                "bsonType": "date",
                "description": "Data de adição aos favoritos (UTC)"
            }
        }
    }
}


def apply_schemas(db):
    """Aplica os JSON Schemas de validação nas collections do MongoDB.
    
    Usa collMod (alter collection) se a collection já existe,
    ou createCollection se ainda não existe.
    
    Em caso de erro (ex: MongoDB versão antiga ou mongomock), 
    ignora silenciosamente — a validação no Python já cobre.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    schemas = {
        'usuarios': USUARIO_SCHEMA,
        'favoritos': FAVORITO_SCHEMA,
    }
    
    for collection_name, schema in schemas.items():
        try:
            if collection_name in db.list_collection_names():
                db.command('collMod', collection_name, validator=schema)
            else:
                db.create_collection(collection_name, validator=schema)
            logger.info("Schema aplicado na collection '%s'", collection_name)
        except Exception as e:
            # mongomock e versões antigas não suportam collMod/validator
            logger.debug("Schema validation não aplicado em '%s': %s", collection_name, e)
