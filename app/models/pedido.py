"""
Model de Pedido: representa uma compra fechada pelo cliente no site
(carrinho + dados de entrega + forma de pagamento).

Cada item do pedido guarda uma "fotografia" do produto no momento da
compra (nome e preco), para que o historico do pedido nunca mude mesmo
que o produto seja editado ou excluido depois no painel administrativo.
"""

import re
from datetime import datetime, timezone
from decimal import Decimal
from urllib.parse import quote

from app.extensions import db
from app.utils.moeda import formatar_moeda

FORMAS_PAGAMENTO = {
    "dinheiro": "Dinheiro na entrega",
    "cartao": "Cartao na entrega",
    "pix": "Pix",
}

STATUS_PEDIDO = {
    "novo": "Novo",
    "concluido": "Concluido",
}


class Pedido(db.Model):
    """Um pedido feito pelo cliente atraves do carrinho do site."""

    __tablename__ = "pedidos"

    id = db.Column(db.Integer, primary_key=True)
    criado_em = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # --- Dados do cliente / entrega ---
    nome_cliente = db.Column(db.String(120), nullable=False)
    telefone_cliente = db.Column(db.String(30), nullable=False)
    # CEP e numero separados da rua de proposito -- alem de mais rapido de
    # preencher, um endereco estruturado assim monta um link do Google Maps
    # bem mais preciso do que so texto livre (ver google_maps_link()).
    cep = db.Column(db.String(9), nullable=True)
    endereco = db.Column(db.String(255), nullable=False)
    numero = db.Column(db.String(20), nullable=False)
    # Sem campo de cidade de proposito: entregas sao sempre na mesma cidade
    # do estabelecimento, entao pedir isso no checkout seria redundante.
    bairro = db.Column(db.String(120), nullable=False)
    complemento = db.Column(db.String(255), nullable=True)
    observacoes = db.Column(db.Text, nullable=True)

    # --- Pagamento ---
    forma_pagamento = db.Column(db.String(30), nullable=False)
    # Texto livre (ex: "troco para R$50" ou "nao precisa") -- ver forms.py
    # para o motivo de nao ser um campo numerico.
    troco_para = db.Column(db.String(50), nullable=True)

    # --- Acompanhamento simples pelo admin ---
    status = db.Column(db.String(20), nullable=False, default="novo")

    itens = db.relationship(
        "ItemPedido", backref="pedido", lazy=True, cascade="all, delete-orphan"
    )

    def forma_pagamento_label(self):
        return FORMAS_PAGAMENTO.get(self.forma_pagamento, self.forma_pagamento)

    def status_label(self):
        return STATUS_PEDIDO.get(self.status, self.status)

    def telefone_somente_digitos(self):
        return re.sub(r"\D", "", self.telefone_cliente or "")

    def telefone_whatsapp_link(self):
        """Link pronto para o admin chamar o cliente no WhatsApp (wa.me)."""
        digitos = self.telefone_somente_digitos()
        if not digitos:
            return None
        if not digitos.startswith("55"):
            digitos = "55" + digitos
        return f"https://wa.me/{digitos}"

    def telefone_ligar_link(self):
        """Link 'tel:' para o admin ligar direto pelo navegador/celular."""
        digitos = self.telefone_somente_digitos()
        if not digitos:
            return None
        if not digitos.startswith("55"):
            digitos = "55" + digitos
        return f"tel:+{digitos}"

    def endereco_completo(self):
        partes = [f"{self.endereco}, {self.numero}"]
        if self.bairro:
            partes.append(self.bairro)
        if self.cep:
            partes.append(self.cep)
        return " - ".join(partes)

    def google_maps_link(self):
        """Link de busca no Google Maps a partir do endereco estruturado do pedido."""
        return f"https://www.google.com/maps/search/?api=1&query={quote(self.endereco_completo())}"

    def mensagem_para_entregador(self):
        """Texto pronto (endereco, pagamento e itens) para mandar ao entregador via WhatsApp."""
        linhas = [
            f"Pedido #{self.id}",
            f"Cliente: {self.nome_cliente}",
            f"Telefone: {self.telefone_cliente}",
        ]
        if self.cep:
            linhas.append(f"CEP: {self.cep}")
        linhas.append(f"Endereco: {self.endereco}, {self.numero} - {self.bairro}")
        if self.complemento:
            linhas.append(f"Complemento: {self.complemento}")
        linhas.append(f"Mapa: {self.google_maps_link()}")

        linhas += ["", f"Pagamento: {self.forma_pagamento_label()}"]
        if self.troco_para:
            linhas.append(f"Troco para: {self.troco_para}")

        linhas += ["", "Itens:"]
        for item in self.itens:
            linhas.append(f"{item.quantidade}x {item.nome_produto}")
        linhas.append(f"Total: {self.total_formatado()}")

        if self.observacoes:
            linhas += ["", f"Obs: {self.observacoes}"]

        return "\n".join(linhas)

    def total(self):
        total = Decimal("0.00")
        for item in self.itens:
            total += item.subtotal()
        return total

    def total_formatado(self):
        return formatar_moeda(self.total())

    def __repr__(self):
        return f"<Pedido #{self.id} {self.nome_cliente}>"


class ItemPedido(db.Model):
    """Uma linha do pedido: um produto, sua quantidade e o preco no momento da compra."""

    __tablename__ = "itens_pedido"

    id = db.Column(db.Integer, primary_key=True)
    pedido_id = db.Column(db.Integer, db.ForeignKey("pedidos.id"), nullable=False)
    # Nullable de proposito: se o produto for excluido depois, o item do
    # pedido continua existindo (com o nome/preco ja fotografados abaixo).
    produto_id = db.Column(db.Integer, db.ForeignKey("produtos.id"), nullable=True)

    nome_produto = db.Column(db.String(120), nullable=False)
    preco_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False, default=1)

    def subtotal(self):
        preco = self.preco_unitario if isinstance(self.preco_unitario, Decimal) else Decimal(str(self.preco_unitario))
        return preco * self.quantidade

    def preco_unitario_formatado(self):
        preco = self.preco_unitario if isinstance(self.preco_unitario, Decimal) else Decimal(str(self.preco_unitario))
        return formatar_moeda(preco)

    def subtotal_formatado(self):
        return formatar_moeda(self.subtotal())

    def __repr__(self):
        return f"<ItemPedido {self.quantidade}x {self.nome_produto}>"
