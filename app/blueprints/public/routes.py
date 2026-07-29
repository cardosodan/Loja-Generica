"""
Blueprint publico: paginas que qualquer visitante do site pode ver
(inicio, sobre, produtos/servicos, contato, carrinho e checkout). Nenhuma
rota aqui exige login -- e o site "vitrine" da empresa.
"""

from flask import Blueprint, render_template, redirect, url_for, flash, request, session, abort

from app.extensions import db
from app.forms import PedidoForm
from app.models import Produto, Pedido, ItemPedido
from app.utils import carrinho
from app.utils.email import enviar_email_novo_pedido

public_bp = Blueprint("public", __name__, template_folder="../../templates/public")


@public_bp.context_processor
def injetar_contagem_carrinho():
    return {"total_itens_carrinho": carrinho.contar_itens()}


@public_bp.route("/")
def inicio():
    return render_template("public/inicio.html")


@public_bp.route("/sobre")
def sobre():
    return render_template("public/sobre.html")


@public_bp.route("/produtos")
def produtos():
    lista_produtos = Produto.query.order_by(Produto.disponivel.desc(), Produto.nome.asc()).all()
    return render_template("public/produtos.html", produtos=lista_produtos)


@public_bp.route("/contato")
def contato():
    return render_template("public/contato.html")


# ---------------------------------------------------------------------------
# Carrinho de compras
# ---------------------------------------------------------------------------

@public_bp.route("/carrinho/adicionar/<int:produto_id>", methods=["POST"])
def adicionar_ao_carrinho(produto_id):
    produto = Produto.query.get_or_404(produto_id)
    if not produto.disponivel:
        flash(f'"{produto.nome}" esta esgotado no momento.', "erro")
        return redirect(url_for("public.produtos"))

    try:
        quantidade = int(request.form.get("quantidade", 1))
    except (TypeError, ValueError):
        quantidade = 1
    quantidade = max(1, min(quantidade, 99))

    carrinho.adicionar_item(produto.id, quantidade)
    flash(f'"{produto.nome}" adicionado ao carrinho.', "sucesso")
    return redirect(url_for("public.produtos"))


@public_bp.route("/carrinho")
def ver_carrinho():
    itens = carrinho.obter_itens()
    total = carrinho.calcular_total(itens)
    return render_template("public/carrinho.html", itens=itens, total=total)


@public_bp.route("/carrinho/atualizar/<int:produto_id>", methods=["POST"])
def atualizar_carrinho(produto_id):
    try:
        quantidade = int(request.form.get("quantidade", 1))
    except (TypeError, ValueError):
        quantidade = 1
    carrinho.atualizar_quantidade(produto_id, max(0, min(quantidade, 99)))
    return redirect(url_for("public.ver_carrinho"))


@public_bp.route("/carrinho/remover/<int:produto_id>", methods=["POST"])
def remover_do_carrinho(produto_id):
    carrinho.remover_item(produto_id)
    flash("Item removido do carrinho.", "sucesso")
    return redirect(url_for("public.ver_carrinho"))


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------

@public_bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    itens = carrinho.obter_itens()
    if not itens:
        flash("Seu carrinho esta vazio.", "aviso")
        return redirect(url_for("public.produtos"))

    form = PedidoForm()
    total = carrinho.calcular_total(itens)

    if form.validate_on_submit():
        # Confere o carrinho de novo -- pode ter mudado (produto esgotado
        # por outro pedido, etc) entre abrir o checkout e enviar o formulario.
        itens = carrinho.obter_itens()
        if not itens:
            flash("Seu carrinho ficou vazio. Adicione os itens novamente.", "erro")
            return redirect(url_for("public.produtos"))

        pedido = Pedido(
            nome_cliente=form.nome.data.strip(),
            telefone_cliente=form.telefone.data.strip(),
            cep=(form.cep.data or "").strip() or None,
            endereco=form.endereco.data.strip(),
            numero=form.numero.data.strip(),
            bairro=form.bairro.data.strip(),
            complemento=(form.complemento.data or "").strip() or None,
            observacoes=(form.observacoes.data or "").strip() or None,
            forma_pagamento=form.forma_pagamento.data,
            troco_para=(form.troco_para.data or "").strip() or None
            if form.forma_pagamento.data == "dinheiro"
            else None,
        )

        for item in itens:
            produto = item["produto"]
            pedido.itens.append(
                ItemPedido(
                    produto_id=produto.id,
                    nome_produto=produto.nome,
                    preco_unitario=item["preco_unitario"],
                    quantidade=item["quantidade"],
                )
            )

        db.session.add(pedido)
        db.session.commit()

        carrinho.limpar_carrinho()
        session["ultimo_pedido_id"] = pedido.id

        enviar_email_novo_pedido(pedido)

        flash("Pedido enviado com sucesso! A loja vai entrar em contato para confirmar.", "sucesso")
        return redirect(url_for("public.confirmacao_pedido", pedido_id=pedido.id))

    return render_template("public/checkout.html", form=form, itens=itens, total=total)


@public_bp.route("/pedido/<int:pedido_id>/confirmacao")
def confirmacao_pedido(pedido_id):
    # So mostra a confirmacao para quem acabou de fazer ESSE pedido nesta
    # mesma sessao -- evita que o numero do pedido na URL exponha os dados
    # de entrega de outro cliente para quem so adivinhar o ID.
    if session.get("ultimo_pedido_id") != pedido_id:
        abort(404)
    pedido = Pedido.query.get_or_404(pedido_id)
    return render_template("public/pedido_confirmacao.html", pedido=pedido)
