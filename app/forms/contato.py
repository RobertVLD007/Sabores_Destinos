"""
app/forms/contato.py — Formulário de contato (para uso futuro).

Pronto para ser integrado quando uma rota de contato for implementada.
"""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length


class ContatoForm(FlaskForm):
    """Valida dados de contato: nome + email + mensagem."""

    class Meta:
        csrf = False

    nome = StringField('Nome', validators=[
        DataRequired(message="Nome é obrigatório."),
        Length(min=1, max=100, message="Nome deve ter entre 1 e 100 caracteres.")
    ])
    email = StringField('Email', validators=[
        DataRequired(message="Email é obrigatório."),
        Email(message="Formato de email inválido.")
    ])
    mensagem = TextAreaField('Mensagem', validators=[
        DataRequired(message="Mensagem é obrigatória."),
        Length(min=10, max=2000, message="Mensagem deve ter entre 10 e 2000 caracteres.")
    ])
