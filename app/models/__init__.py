# Models package
from app.models.models import (
    get_db,
    criar_usuario,
    buscar_usuario_por_email,
    buscar_usuario_por_id,
    listar_usuarios,
    atualizar_role,
    verificar_senha,
    adicionar_favorito,
    remover_favorito,
    listar_favoritos,
    verificar_favorito
)