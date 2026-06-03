"""
app/forms/__init__.py — Re-exporta todos os formulários WTForms.

Uso:
    from app.forms import LoginForm, RegistroForm
    from app.forms import ContatoForm
    from app.forms import BuscaForm
"""
from app.forms.auth import LoginForm, RegistroForm
from app.forms.contato import ContatoForm
from app.forms.busca import BuscaForm

__all__ = [
    'LoginForm',
    'RegistroForm',
    'ContatoForm',
    'BuscaForm',
]
