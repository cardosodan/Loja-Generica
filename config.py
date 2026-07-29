"""
Configuracoes da aplicacao.

Os valores sao lidos do arquivo .env (veja .env.example) atraves da
biblioteca python-dotenv. Isso evita que senhas e chaves fiquem
"hardcoded" (escritas direto) no codigo-fonte.
"""

import os
from dotenv import load_dotenv

# Diretorio raiz do projeto (onde este arquivo config.py esta localizado)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Carrega as variaveis do arquivo .env para o ambiente do processo
load_dotenv(os.path.join(BASE_DIR, ".env"))


def _resolver_uri_sqlite(uri):
    """
    Se a URI for um SQLite com caminho RELATIVO (ex: "sqlite:///site.db"),
    converte para caminho absoluto baseado na raiz do projeto.

    Isso e necessario porque o Flask-SQLAlchemy resolve caminhos SQLite
    relativos em relacao a pasta "instance/" do Flask (e nao a raiz do
    projeto), o que criaria o banco em um lugar inesperado
    (instance/site.db) para quem so olhar o .env. Com o caminho absoluto,
    o banco sempre fica onde o README documenta: na raiz do projeto.
    """
    prefixo = "sqlite:///"
    if uri.startswith(prefixo):
        caminho = uri[len(prefixo):]
        if not os.path.isabs(caminho):
            return prefixo + os.path.join(BASE_DIR, caminho)
    return uri


class Config:
    """Configuracao base, usada em desenvolvimento e producao."""

    # Chave secreta usada pelo Flask para assinar sessoes e tokens CSRF.
    # Em producao, SEMPRE defina uma chave forte via variavel de ambiente.
    SECRET_KEY = os.environ.get("SECRET_KEY", "chave-insegura-apenas-para-dev")

    # Conexao com o banco de dados. Por padrao, um arquivo SQLite local,
    # salvo na raiz do projeto (veja _resolver_uri_sqlite acima).
    SQLALCHEMY_DATABASE_URI = _resolver_uri_sqlite(
        os.environ.get("DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "site.db"))
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Pasta onde as imagens enviadas pelo painel administrativo sao salvas.
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")

    # Tamanho maximo de upload aceito (em bytes). Protege contra o envio
    # de arquivos gigantes que poderiam derrubar o servidor.
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024))

    # Extensoes de imagem permitidas para upload (logo, banner, fotos de produto)
    EXTENSOES_IMAGEM_PERMITIDAS = {"png", "jpg", "jpeg", "webp", "gif"}

    # Credenciais usadas apenas pelo script de seed / criacao do admin inicial
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

    # Envio de e-mail (aviso de novo pedido para a loja). Sao credenciais da
    # CAIXA POSTAL que envia o aviso (infraestrutura, ficam so no .env) --
    # o destinatario (para onde o aviso vai) e configurado pelo proprio
    # dono da loja em Admin > Configuracoes > "E-mail para receber pedidos".
    # Deixe MAIL_SERVER em branco para desativar o envio de e-mail: o
    # pedido continua sendo salvo normalmente e aparece em Admin > Pedidos.
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "true").lower() == "true"
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER") or MAIL_USERNAME


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # Em producao, os cookies de sessao so devem trafegar via HTTPS.
    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True


# Mapa usado pela app factory para escolher a configuracao certa
config_por_nome = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
