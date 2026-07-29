"""
Script para criar (ou resetar a senha de) um usuario administrador.

Uso interativo (pede usuario e senha na tela):
    python scripts/criar_admin.py

Uso nao-interativo (util para automatizar, ex: primeiro deploy):
    python scripts/criar_admin.py --username admin --password "minhaSenhaForte123"

Se o usuario informado ja existir, o script apenas atualiza a senha dele.
"""

import argparse
import getpass
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db
from app.models import Usuario


def criar_ou_atualizar_admin(username, password):
    app = create_app()

    with app.app_context():
        db.create_all()

        usuario = Usuario.query.filter_by(username=username).first()
        if usuario is None:
            usuario = Usuario(username=username)
            db.session.add(usuario)
            acao = "criado"
        else:
            acao = "atualizado (senha trocada)"

        usuario.set_senha(password)
        db.session.commit()
        print(f'Usuario "{username}" {acao} com sucesso.')


def main():
    parser = argparse.ArgumentParser(description="Cria ou atualiza um usuario administrador.")
    parser.add_argument("--username", help="Nome de usuario do admin")
    parser.add_argument("--password", help="Senha do admin (evite usar em terminais compartilhados/historico)")
    args = parser.parse_args()

    username = args.username or input("Nome de usuario do admin: ").strip()
    if not username:
        print("Nome de usuario nao pode ser vazio.")
        sys.exit(1)

    password = args.password or getpass.getpass("Senha do admin: ")
    if len(password) < 6:
        print("A senha deve ter pelo menos 6 caracteres.")
        sys.exit(1)

    criar_ou_atualizar_admin(username, password)


if __name__ == "__main__":
    main()
