"""
Blueprint administrativo (/admin): tudo aqui exige login
(@login_required em cada rota, sem excecao). E onde o dono do site
gerencia produtos/servicos e os textos institucionais.
"""

from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from app.extensions import db
from app.forms import ProdutoForm, ConfiguracaoForm, TrocarSenhaForm
from app.models import Produto, ConfiguracaoSite, Pedido
from app.utils.uploads import salvar_imagem, remover_imagem

admin_bp = Blueprint("admin", __name__, template_folder="../../templates/admin")


@admin_bp.context_processor
def injetar_contagem_pedidos_novos():
    return {"total_pedidos_novos_nav": Pedido.query.filter_by(status="novo").count()}


@admin_bp.route("/")
@login_required
def dashboard():
    total_produtos = Produto.query.count()
    total_esgotados = Produto.query.filter_by(disponivel=False).count()
    total_disponiveis = total_produtos - total_esgotados
    total_pedidos_novos = Pedido.query.filter_by(status="novo").count()
    return render_template(
        "admin/dashboard.html",
        total_produtos=total_produtos,
        total_esgotados=total_esgotados,
        total_disponiveis=total_disponiveis,
        total_pedidos_novos=total_pedidos_novos,
    )


# ---------------------------------------------------------------------------
# CRUD de Produtos
# ---------------------------------------------------------------------------

@admin_bp.route("/produtos")
@login_required
def listar_produtos():
    lista_produtos = Produto.query.order_by(Produto.nome.asc()).all()
    return render_template("admin/produtos_lista.html", produtos=lista_produtos)


@admin_bp.route("/produtos/novo", methods=["GET", "POST"])
@login_required
def novo_produto():
    form = ProdutoForm()
    if form.validate_on_submit():
        produto = Produto(
            nome=form.nome.data.strip(),
            descricao=form.descricao.data,
            preco=form.preco.data,
            disponivel=form.disponivel.data,
        )

        try:
            nome_arquivo = salvar_imagem(form.imagem.data, "produtos")
            if nome_arquivo:
                produto.imagem = nome_arquivo
        except ValueError as erro:
            flash(str(erro), "erro")
            return render_template("admin/produto_form.html", form=form, titulo="Novo produto")

        db.session.add(produto)
        db.session.commit()
        flash(f'Produto "{produto.nome}" cadastrado com sucesso!', "sucesso")
        return redirect(url_for("admin.listar_produtos"))

    return render_template("admin/produto_form.html", form=form, titulo="Novo produto")


@admin_bp.route("/produtos/<int:produto_id>/editar", methods=["GET", "POST"])
@login_required
def editar_produto(produto_id):
    produto = Produto.query.get_or_404(produto_id)
    form = ProdutoForm(obj=produto)

    if request.method == "GET":
        # DecimalField precisa do valor como Decimal para exibir certo no campo
        try:
            form.preco.data = Decimal(produto.preco)
        except (InvalidOperation, TypeError):
            pass

    if form.validate_on_submit():
        produto.nome = form.nome.data.strip()
        produto.descricao = form.descricao.data
        produto.preco = form.preco.data
        produto.disponivel = form.disponivel.data

        try:
            nome_arquivo = salvar_imagem(form.imagem.data, "produtos", arquivo_antigo=produto.imagem)
            if nome_arquivo:
                produto.imagem = nome_arquivo
        except ValueError as erro:
            flash(str(erro), "erro")
            return render_template(
                "admin/produto_form.html", form=form, titulo="Editar produto", produto=produto
            )

        db.session.commit()
        flash(f'Produto "{produto.nome}" atualizado com sucesso!', "sucesso")
        return redirect(url_for("admin.listar_produtos"))

    return render_template(
        "admin/produto_form.html", form=form, titulo="Editar produto", produto=produto
    )


@admin_bp.route("/produtos/<int:produto_id>/excluir", methods=["POST"])
@login_required
def excluir_produto(produto_id):
    produto = Produto.query.get_or_404(produto_id)
    remover_imagem("produtos", produto.imagem)
    nome = produto.nome
    db.session.delete(produto)
    db.session.commit()
    flash(f'Produto "{nome}" excluido.', "sucesso")
    return redirect(url_for("admin.listar_produtos"))


@admin_bp.route("/produtos/<int:produto_id>/alternar-disponibilidade", methods=["POST"])
@login_required
def alternar_disponibilidade(produto_id):
    produto = Produto.query.get_or_404(produto_id)
    produto.disponivel = not produto.disponivel
    db.session.commit()
    status = "disponivel" if produto.disponivel else "esgotado"
    flash(f'Produto "{produto.nome}" marcado como {status}.', "sucesso")
    return redirect(url_for("admin.listar_produtos"))


# ---------------------------------------------------------------------------
# Pedidos feitos pelo site (carrinho + checkout)
# ---------------------------------------------------------------------------

@admin_bp.route("/pedidos")
@login_required
def listar_pedidos():
    lista_pedidos = Pedido.query.order_by(Pedido.criado_em.desc()).all()
    return render_template("admin/pedidos_lista.html", pedidos=lista_pedidos)


@admin_bp.route("/pedidos/<int:pedido_id>")
@login_required
def detalhe_pedido(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    return render_template("admin/pedido_detalhe.html", pedido=pedido)


@admin_bp.route("/pedidos/<int:pedido_id>/marcar-atendido", methods=["POST"])
@login_required
def marcar_pedido_atendido(pedido_id):
    pedido = Pedido.query.get_or_404(pedido_id)
    pedido.status = "concluido" if pedido.status != "concluido" else "novo"
    db.session.commit()
    flash(f'Pedido #{pedido.id} marcado como "{pedido.status_label()}".', "sucesso")
    return redirect(url_for("admin.listar_pedidos"))


# ---------------------------------------------------------------------------
# Configuracoes do site (textos institucionais, contato, logo, banner, cores)
# ---------------------------------------------------------------------------

@admin_bp.route("/configuracoes", methods=["GET", "POST"])
@login_required
def configuracoes():
    config = ConfiguracaoSite.obter()
    form = ConfiguracaoForm(obj=config)

    if form.validate_on_submit():
        config.nome_empresa = form.nome_empresa.data.strip()
        config.descricao_curta = form.descricao_curta.data
        config.texto_sobre = form.texto_sobre.data
        config.endereco = form.endereco.data
        config.telefone = form.telefone.data
        config.whatsapp = form.whatsapp.data
        config.horario_funcionamento = form.horario_funcionamento.data
        config.mapa_embed_url = form.mapa_embed_url.data
        config.email_pedidos = form.email_pedidos.data
        config.whatsapp_entregador_padrao = form.whatsapp_entregador_padrao.data
        config.cor_primaria = form.cor_primaria.data
        config.cor_secundaria = form.cor_secundaria.data

        try:
            novo_logo = salvar_imagem(form.logo.data, "site", arquivo_antigo=config.logo)
            if novo_logo:
                config.logo = novo_logo

            novo_banner = salvar_imagem(form.banner.data, "site", arquivo_antigo=config.banner)
            if novo_banner:
                config.banner = novo_banner
        except ValueError as erro:
            flash(str(erro), "erro")
            return render_template("admin/configuracoes.html", form=form, config=config)

        db.session.commit()
        flash("Configuracoes atualizadas com sucesso!", "sucesso")
        return redirect(url_for("admin.configuracoes"))

    return render_template("admin/configuracoes.html", form=form, config=config)


# ---------------------------------------------------------------------------
# Troca de senha do usuario logado
# ---------------------------------------------------------------------------

@admin_bp.route("/senha", methods=["GET", "POST"])
@login_required
def trocar_senha():
    form = TrocarSenhaForm()

    if form.validate_on_submit():
        if not current_user.checar_senha(form.senha_atual.data):
            flash("Senha atual incorreta.", "erro")
        elif form.nova_senha.data != form.confirmar_senha.data:
            flash("A confirmacao de senha nao confere com a nova senha.", "erro")
        else:
            current_user.set_senha(form.nova_senha.data)
            db.session.commit()
            flash("Senha alterada com sucesso!", "sucesso")
            return redirect(url_for("admin.dashboard"))

    return render_template("admin/trocar_senha.html", form=form)
