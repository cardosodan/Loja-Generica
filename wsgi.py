"""
Ponto de entrada usado em PRODUCAO pelo Gunicorn.

Exemplo de uso (veja tambem deploy/exemplo-servico.service):
    gunicorn -c gunicorn.conf.py wsgi:app
"""

import os
from app import create_app

app = create_app(os.environ.get("FLASK_ENV", "production"))
