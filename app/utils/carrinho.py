"""
Carrinho de compras guardado na sessao do navegador (nao no banco) ate o
cliente fechar o pedido no checkout -- so vira um Pedido de verdade quando
a compra e realmente confirmada, evitando linhas de banco para carrinhos
abandonados.

Formato salvo na sessao: {"<produto_id>": quantidade} -- chaves como string
porque a sessao do Flask e serializada em JSON, que nao aceita chaves int.
"""

from decimal import Decimal

from flask import session

from app.models import Produto

CHAVE_SESSAO = "carrinho"


def _preco_decimal(produto):
    """Garante Decimal mesmo que o backend do banco devolva float."""
    return produto.preco if isinstance(produto.preco, Decimal) else Decimal(str(produto.preco))


def _carrinho_bruto():
    return session.get(CHAVE_SESSAO, {})


def _salvar(carrinho):
    session[CHAVE_SESSAO] = carrinho
    session.modified = True


def adicionar_item(produto_id, quantidade=1):
    carrinho = _carrinho_bruto()
    chave = str(produto_id)
    carrinho[chave] = carrinho.get(chave, 0) + max(1, quantidade)
    _salvar(carrinho)


def atualizar_quantidade(produto_id, quantidade):
    carrinho = _carrinho_bruto()
    chave = str(produto_id)
    if quantidade <= 0:
        carrinho.pop(chave, None)
    else:
        carrinho[chave] = quantidade
    _salvar(carrinho)


def remover_item(produto_id):
    carrinho = _carrinho_bruto()
    carrinho.pop(str(produto_id), None)
    _salvar(carrinho)


def limpar_carrinho():
    session.pop(CHAVE_SESSAO, None)


def obter_itens():
    """
    Retorna a lista de itens do carrinho ja resolvida contra o banco
    (produto atual, preco atual, subtotal). Produtos excluidos ou marcados
    como esgotados desde que foram adicionados sao removidos do carrinho
    aqui mesmo, para o cliente nunca fechar um pedido com um item que a
    loja nao pode mais entregar.
    """
    carrinho = _carrinho_bruto()
    itens = []
    alterado = False

    for chave, quantidade in list(carrinho.items()):
        try:
            produto_id = int(chave)
        except (TypeError, ValueError):
            carrinho.pop(chave, None)
            alterado = True
            continue

        produto = Produto.query.get(produto_id)
        if produto is None or not produto.disponivel:
            carrinho.pop(chave, None)
            alterado = True
            continue

        preco = _preco_decimal(produto)
        itens.append({
            "produto": produto,
            "quantidade": quantidade,
            "preco_unitario": preco,
            "subtotal": preco * quantidade,
        })

    if alterado:
        _salvar(carrinho)

    return itens


def calcular_total(itens):
    total = Decimal("0.00")
    for item in itens:
        total += item["subtotal"]
    return total


def contar_itens():
    return sum(_carrinho_bruto().values())
