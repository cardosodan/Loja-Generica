"""
Instancias das extensoes Flask usadas pela aplicacao.

Ficam centralizadas neste arquivo (sem estarem ligadas a um app especifico
ainda) para evitar importacao circular: os models e os blueprints importam
"db", "login_manager" etc. daqui, e a app factory (app/__init__.py) e quem
de fato "liga" essas extensoes a aplicacao Flask, chamando .init_app(app).
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_mail import Mail

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
mail = Mail()

# Para onde o Flask-Login redireciona quando uma rota @login_required
# e acessada sem estar logado.
login_manager.login_view = "auth.login"
login_manager.login_message = "Faca login para acessar esta pagina."
login_manager.login_message_category = "aviso"
