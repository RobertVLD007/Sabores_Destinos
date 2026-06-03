from flask import Blueprint, request, redirect, url_for, session, flash, jsonify, render_template
from werkzeug.datastructures import MultiDict
from app.routes.auth import login_required
from app.models import models

favoritos_bp = Blueprint('favoritos', __name__)


# ==================== HELPERS ====================




# ==================== ROTAS ====================

@favoritos_bp.route('/', methods=['GET'])
@login_required
def listar_favoritos(user_id, **kwargs):
    """Lista favoritos do usuário — SSR (HTML) ou JSON (API)."""
    favoritos = models.listar_favoritos(user_id)
    
    locais = []
    for f in favoritos:
        poi_data = f.get('poi_data', {})
        locais.append({
            'id': f['poi_id'],
            'nome': poi_data.get('nome'),
            'tipo': poi_data.get('tipo'),
            'cidade': poi_data.get('cidade'),
            'estado': poi_data.get('estado'),
            'latitude': poi_data.get('latitude'),
            'longitude': poi_data.get('longitude'),
            'media_preco': poi_data.get('media_preco'),
            'descricao': poi_data.get('descricao')
        })
    
    if request.is_json or request.content_type == 'application/json':
        return jsonify({'favoritos': locais}), 200
    
    # SSR: renderiza template
    favoritos_ids = {str(loc['id']) for loc in locais}
    return render_template('index.html', locais=locais, is_favoritos_page=True, favoritos_ids=favoritos_ids)


@favoritos_bp.route('/toggle', methods=['POST'])
@login_required
def toggle_favorito(user_id, **kwargs):
    """Adiciona ou remove um favorito via Form POST (SSR)."""
    poi_id = request.form.get('poi_id')
    poi_data = {
        'nome': request.form.get('nome'),
        'tipo': request.form.get('tipo'),
        'cidade': request.form.get('cidade'),
        'estado': request.form.get('estado'),
        'latitude': request.form.get('latitude'),
        'longitude': request.form.get('longitude'),
        'media_preco': request.form.get('media_preco'),
        'descricao': request.form.get('descricao')
    }
    
    if not poi_id:
        flash('ID do lugar é necessário', 'error')
        return redirect(request.referrer or url_for('main.index'))
    
    is_favorite = models.verificar_favorito(user_id, poi_id)
    
    if is_favorite:
        models.remover_favorito(user_id, poi_id)
        flash('Lugar removido dos favoritos.', 'info')
    else:
        models.adicionar_favorito(user_id, poi_id, poi_data)
        flash('Lugar adicionado aos favoritos!', 'success')
        
    return redirect(request.referrer or url_for('main.index'))


@favoritos_bp.route('/', methods=['POST'])
@login_required
def add_favorito_json(user_id, **kwargs):
    """Adiciona um favorito via JSON (API) — usado pelos testes."""
    if not (request.is_json or request.content_type == 'application/json'):
        return jsonify({'error': 'Content-Type deve ser application/json'}), 400
    
    raw = request.get_json(silent=True) or {}
    
    # Anti NoSQL injection
    poi_id = raw.get('poi_id')
    if not isinstance(poi_id, str):
        return jsonify({'error': 'poi_id deve ser uma string'}), 400
    
    if not poi_id:
        return jsonify({'error': 'poi_id é obrigatório'}), 400
    
    poi_data = raw.get('poi_data', {})
    # Sanitizar poi_data: todos os valores devem ser strings ou números
    if not isinstance(poi_data, dict):
        return jsonify({'error': 'poi_data deve ser um objeto'}), 400
    for key, value in poi_data.items():
        if not isinstance(key, str):
            return jsonify({'error': f'Chave inválida em poi_data'}), 400
        if value is not None and not isinstance(value, (str, int, float)):
            return jsonify({'error': f'Campo poi_data.{key} tem tipo inválido'}), 400
    
    # Verificar duplicata
    if models.verificar_favorito(user_id, poi_id):
        return jsonify({'error': 'Este lugar já está nos favoritos.'}), 400
    
    models.adicionar_favorito(user_id, poi_id, poi_data)
    return jsonify({'success': True, 'message': 'Favorito adicionado.'}), 201


@favoritos_bp.route('/<poi_id>', methods=['GET'])
@login_required
def check_favorito_json(user_id, poi_id, **kwargs):
    """Verifica se um POI é favorito — JSON (API)."""
    is_fav = models.verificar_favorito(user_id, poi_id)
    return jsonify({'is_favorite': is_fav}), 200


@favoritos_bp.route('/', methods=['DELETE'])
@login_required
def remove_favorito_json(user_id, **kwargs):
    """Remove um favorito via JSON (API) — usado pelos testes."""
    if not (request.is_json or request.content_type == 'application/json'):
        return jsonify({'error': 'Content-Type deve ser application/json'}), 400
    
    raw = request.get_json(silent=True) or {}
    
    poi_id = raw.get('poi_id')
    if not isinstance(poi_id, str):
        return jsonify({'error': 'poi_id deve ser uma string'}), 400
    
    if not poi_id:
        return jsonify({'error': 'poi_id é obrigatório'}), 400
    
    removed = models.remover_favorito(user_id, poi_id)
    if not removed:
        return jsonify({'error': 'Favorito não encontrado.'}), 404
    
    return jsonify({'success': True, 'message': 'Favorito removido.'}), 200