"""
app/forms/busca.py — Formulário de busca/filtros (referência).

Usado para documentação e validação futura dos filtros de busca.
Atualmente os filtros são lidos via request.args nas rotas GET.
"""
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField
from wtforms.validators import Optional, Length


class BuscaForm(FlaskForm):
    """Valida parâmetros de busca: cidade + tipo de local."""

    class Meta:
        csrf = False

    cidade = StringField('Cidade', validators=[
        Optional(),
        Length(max=100, message="Nome da cidade muito longo.")
    ])
    tipo = SelectField('Tipo', choices=[
        ('todos', 'Todos'),
        ('turismo', 'Turismo'),
        ('restaurante', 'Restaurante')
    ], validators=[
        Optional()
    ])
