"""
App factory: funcao create_app() monta e devolve a aplicacao Flask
pronta para uso, tanto para rodar localmente (run.py) quanto para
rodar em producao via Gunicorn (wsgi.py).

Usar o padrao de "application factory" (em vez de criar o app direto no
nivel do modulo) evita importacao circular entre extensoes, models e
blueprints, e facilita testes automatizados no futuro.
"""

import os
from datetime import datetime

from flask import Flask

from config import config_por_nome
from app.extensions import db, migrate, login_manager, csrf, mail


def create_app(config_name=None):
    app = Flask(__name__)

    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")
    app.config.from_object(config_por_nome.get(config_name, config_por_nome["default"]))

    # --- Inicializa as extensoes com a aplicacao ---
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    mail.init_app(app)

    # Garante que as pastas de upload existam (evita erro no primeiro upload)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "produtos"), exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "site"), exist_ok=True)

    # --- Models (precisam ser importados para o Flask-Migrate enxergar as tabelas) ---
    from app.models import Usuario  # noqa: F401

    @login_manager.user_loader
    def carregar_usuario(user_id):
        return Usuario.query.get(int(user_id))

    # --- Blueprints ---
    from app.blueprints.public.routes import public_bp
    from app.blueprints.admin.routes import admin_bp
    from app.blueprints.auth.routes import auth_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(auth_bp, url_prefix="/admin")

    # --- Dados de configuracao do site disponiveis em qualquer template ---
    @app.context_processor
    def injetar_configuracao_site():
        from app.models import ConfiguracaoSite

        return {
            "config_site": ConfiguracaoSite.obter(),
            "ano_atual": datetime.now().year,
        }

    # --- Filtro de template para formatar valores em Reais (ex: "R$ 1.234,56") ---
    from app.utils.moeda import formatar_moeda

    app.jinja_env.filters["moeda"] = formatar_moeda

    # --- Paginas de erro amigaveis ---
    from flask import render_template

    @app.errorhandler(404)
    def pagina_nao_encontrada(erro):
        return render_template("public/erro.html", codigo=404, mensagem="Pagina nao encontrada."), 404

    @app.errorhandler(413)
    def arquivo_grande_demais(erro):
        return render_template(
            "public/erro.html", codigo=413, mensagem="Arquivo enviado e grande demais."
        ), 413

    @app.errorhandler(500)
    def erro_interno(erro):
        return render_template("public/erro.html", codigo=500, mensagem="Ocorreu um erro interno."), 500

    return app
