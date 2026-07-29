"""
Script de backup do banco de dados SQLite.

Copia o arquivo .db atual para a pasta "backups/", com o nome incluindo
data e hora (ex: backups/site_2026-07-18_14-30-00.db).

Uso manual:
    python scripts/backup_banco.py

Uso automatico via cron (Linux), rodando todo dia as 3h da manha:
    0 3 * * * cd /caminho/do/projeto && /caminho/do/projeto/venv/bin/python scripts/backup_banco.py >> backups/backup.log 2>&1

Por padrao, backups com mais de RETENCAO_DIAS dias sao apagados
automaticamente, para o disco nao encher com o tempo.
"""

import os
import re
import shutil
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config import Config

RETENCAO_DIAS = 30
PASTA_BACKUPS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backups")


def caminho_do_banco():
    """Extrai o caminho do arquivo .db a partir da URI configurada (so funciona para SQLite)."""
    uri = Config.SQLALCHEMY_DATABASE_URI
    prefixo = "sqlite:///"
    if not uri.startswith(prefixo):
        raise RuntimeError(
            "Este script de backup so funciona com banco SQLite. "
            f"DATABASE_URL atual: {uri}"
        )
    return uri[len(prefixo):]


def fazer_backup():
    origem = caminho_do_banco()
    if not os.path.isfile(origem):
        print(f"Arquivo de banco nao encontrado em: {origem}")
        sys.exit(1)

    os.makedirs(PASTA_BACKUPS, exist_ok=True)

    agora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nome_backup = f"site_{agora}.db"
    destino = os.path.join(PASTA_BACKUPS, nome_backup)

    shutil.copy2(origem, destino)
    print(f"Backup criado: {destino}")

    limpar_backups_antigos()


def limpar_backups_antigos():
    """Remove backups com mais de RETENCAO_DIAS dias da pasta de backups."""
    limite_segundos = RETENCAO_DIAS * 24 * 60 * 60
    agora = time.time()

    for nome_arquivo in os.listdir(PASTA_BACKUPS):
        if not re.match(r"^site_.*\.db$", nome_arquivo):
            continue
        caminho = os.path.join(PASTA_BACKUPS, nome_arquivo)
        idade_segundos = agora - os.path.getmtime(caminho)
        if idade_segundos > limite_segundos:
            os.remove(caminho)
            print(f"Backup antigo removido: {nome_arquivo}")


if __name__ == "__main__":
    fazer_backup()
