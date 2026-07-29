"""
Blueprint de autenticacao: login e logout do painel administrativo.

Nao existe cadastro publico de usuarios -- o unico usuario admin e criado
via scripts/criar_admin.py ou scripts/seed.py. Isso e proposital: um site
institucional simples nao precisa de sistema de cadastro de usuarios.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from app.forms import LoginForm
from app.models import Usuario

auth_bp = Blueprint("auth", __name__, template_folder="../../templates/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Se ja estiver logado, manda direto para o dashboard
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(username=form.username.data.strip()).first()

        if usuario is not None and usuario.checar_senha(form.password.data):
            login_user(usuario)
            flash("Login realizado com sucesso!", "sucesso")

            # Evita "open redirect": so aceita redirecionar para uma rota interna
            proxima_pagina = request.args.get("next")
            if proxima_pagina and proxima_pagina.startswith("/"):
                return redirect(proxima_pagina)
            return redirect(url_for("admin.dashboard"))

        flash("Usuario ou senha invalidos.", "erro")

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Voce saiu do painel administrativo.", "sucesso")
    return redirect(url_for("auth.login"))
