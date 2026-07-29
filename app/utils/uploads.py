"""
Funcoes utilitarias para lidar com upload de imagens (logo, banner e fotos
de produto) de forma segura.

Camadas de protecao aplicadas em salvar_imagem():
  1. So aceita extensoes da lista EXTENSOES_IMAGEM_PERMITIDAS (config.py).
  2. Abre o arquivo com Pillow para confirmar que e uma imagem valida de
     verdade, e nao apenas um arquivo malicioso renomeado com extensao
     de imagem.
  3. Gera um nome de arquivo novo e aleatorio (uuid4), o que evita tanto
     sobrescrever arquivos existentes quanto ataques de path traversal
     via nome do arquivo original.
  4. Re-salva (re-codifica) a imagem, o que apaga metadados/EXIF e
     qualquer conteudo escondido que o arquivo original pudesse ter.

O tamanho maximo de upload e limitado globalmente pela configuracao
MAX_CONTENT_LENGTH (ver config.py), que o Flask aplica automaticamente
antes mesmo da requisicao chegar nas rotas.
"""

import os
import uuid

from flask import current_app
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

FORMATO_POR_EXTENSAO = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG",
    "webp": "WEBP",
    "gif": "GIF",
}


def extensao_permitida(nome_arquivo):
    """Confere se o arquivo tem uma extensao de imagem permitida."""
    if not nome_arquivo or "." not in nome_arquivo:
        return False
    extensao = nome_arquivo.rsplit(".", 1)[1].lower()
    return extensao in current_app.config["EXTENSOES_IMAGEM_PERMITIDAS"]


def salvar_imagem(arquivo_upload, subpasta, arquivo_antigo=None):
    """
    Valida e salva uma imagem enviada via formulario.

    arquivo_upload: objeto FileStorage vindo de request.files / form.imagem.data
    subpasta: nome da subpasta dentro de app/static/uploads (ex: "produtos", "site")
    arquivo_antigo: nome do arquivo anterior, que sera apagado se um novo for enviado

    Retorna o nome do novo arquivo salvo, ou None se nenhum arquivo foi enviado.
    Lanca ValueError com uma mensagem amigavel se o arquivo for invalido.
    """
    if not arquivo_upload or not arquivo_upload.filename:
        return None

    nome_original = secure_filename(arquivo_upload.filename)
    if not extensao_permitida(nome_original):
        raise ValueError("Extensao de arquivo nao permitida. Use png, jpg, jpeg, webp ou gif.")

    extensao = nome_original.rsplit(".", 1)[1].lower()

    # Confere que o conteudo do arquivo e realmente uma imagem valida
    try:
        imagem = Image.open(arquivo_upload.stream)
        imagem.verify()
    except (UnidentifiedImageError, OSError):
        raise ValueError("O arquivo enviado nao e uma imagem valida.")

    # Apos o verify() o objeto Image fica inutilizavel, entao reabrimos o stream
    arquivo_upload.stream.seek(0)
    imagem = Image.open(arquivo_upload.stream)

    # JPEG nao suporta transparencia (modo RGBA/LA/P); os demais formatos aceitam
    if extensao in ("jpg", "jpeg"):
        if imagem.mode in ("RGBA", "LA", "P"):
            imagem = imagem.convert("RGB")
    elif imagem.mode == "P":
        imagem = imagem.convert("RGBA")

    novo_nome = f"{uuid.uuid4().hex}.{extensao}"
    pasta_destino = os.path.join(current_app.config["UPLOAD_FOLDER"], subpasta)
    os.makedirs(pasta_destino, exist_ok=True)
    caminho_completo = os.path.join(pasta_destino, novo_nome)

    imagem.save(caminho_completo, format=FORMATO_POR_EXTENSAO[extensao])

    # Se havia um arquivo anterior (troca de logo/banner/foto), remove do disco
    if arquivo_antigo:
        remover_imagem(subpasta, arquivo_antigo)

    return novo_nome


def remover_imagem(subpasta, nome_arquivo):
    """Remove um arquivo de imagem do disco, se ele existir."""
    if not nome_arquivo:
        return
    caminho = os.path.join(current_app.config["UPLOAD_FOLDER"], subpasta, nome_arquivo)
    if os.path.isfile(caminho):
        try:
            os.remove(caminho)
        except OSError:
            pass
