"""
app/forms/auth.py — Formulários de autenticação (Login e Registro).

Estes formulários são usados APENAS para validação de dados.
Funcionam tanto com request.form (SSR) quanto com MultiDict(json) (API).
CSRF desabilitado por form (meta csrf=False) — sem CSRFProtect global.
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, Length


class LoginForm(FlaskForm):
    """Valida dados de login: email + senha."""

    class Meta:
        csrf = False  # CSRF desabilitado — APIs JSON não enviam token CSRF

    email = StringField('Email', validators=[
        DataRequired(message="Email é obrigatório."),
        Email(message="Formato de email inválido.")
    ])
    password = PasswordField('Senha', validators=[
        DataRequired(message="Senha é obrigatória.")
    ])


class RegistroForm(FlaskForm):
    """Valida dados de registro: nome + email + senha (min 6 chars)."""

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
    password = PasswordField('Senha', validators=[
        DataRequired(message="Senha é obrigatória."),
        Length(min=6, message="Senha deve ter no mínimo 6 caracteres.")
    ])
