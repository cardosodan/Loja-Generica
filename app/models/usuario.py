"""Model do usuario administrador do painel."""

from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


class Usuario(UserMixin, db.Model):
    """
    Usuario com acesso ao painel administrativo (/admin).

    Este template usa um modelo simples: nao existe cadastro publico,
    apenas usuarios criados via script (scripts/criar_admin.py) ou
    diretamente no banco.
    """

    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    criado_em = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def set_senha(self, senha_texto_puro):
        """Gera o hash da senha (nunca guardamos a senha em texto puro)."""
        self.senha_hash = generate_password_hash(senha_texto_puro)

    def checar_senha(self, senha_texto_puro):
        """Confere se a senha informada no login bate com o hash salvo."""
        return check_password_hash(self.senha_hash, senha_texto_puro)

    def __repr__(self):
        return f"<Usuario {self.username}>"
