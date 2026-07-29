"""
Script para restaurar um backup do banco de dados SQLite.

Uso:
    python scripts/restaurar_backup.py backups/site_2026-07-18_14-30-00.db

IMPORTANTE: pare a aplicacao (Flask/Gunicorn) antes de restaurar um
backup, para evitar que o site escreva no banco durante a restauracao.

Por seguranca, antes de sobrescrever o banco atual, este script cria uma
copia extra do banco atual em backups/antes-de-restaurar_<data>.db.
"""

import os
import shutil
import sys
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config

PASTA_BACKUPS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups")


def caminho_do_banco():
    uri = Config.SQLALCHEMY_DATABASE_URI
    prefixo = "sqlite:///"
    if not uri.startswith(prefixo):
        raise RuntimeError(f"Este script so funciona com banco SQLite. DATABASE_URL atual: {uri}")
    return uri[len(prefixo):]


def restaurar(caminho_backup):
    if not os.path.isfile(caminho_backup):
        print(f"Arquivo de backup nao encontrado: {caminho_backup}")
        sys.exit(1)

    destino = caminho_do_banco()

    resposta = input(
        f"Isso vai SUBSTITUIR o banco atual ({destino}) pelo conteudo de "
        f"{caminho_backup}. A aplicacao ja foi parada? Digite 'sim' para continuar: "
    )
    if resposta.strip().lower() != "sim":
        print("Operacao cancelada.")
        sys.exit(0)

    if os.path.isfile(destino):
        os.makedirs(PASTA_BACKUPS, exist_ok=True)
        agora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        copia_seguranca = os.path.join(PASTA_BACKUPS, f"antes-de-restaurar_{agora}.db")
        shutil.copy2(destino, copia_seguranca)
        print(f"Copia de seguranca do banco atual criada em: {copia_seguranca}")

    shutil.copy2(caminho_backup, destino)
    print(f"Banco restaurado com sucesso a partir de: {caminho_backup}")
    print("Agora reinicie a aplicacao (Flask/Gunicorn).")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python scripts/restaurar_backup.py <caminho-do-backup.db>")
        sys.exit(1)
    restaurar(sys.argv[1])
