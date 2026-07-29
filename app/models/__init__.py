"""
Reexporta os models para facilitar as importacoes no resto do projeto,
por exemplo: from app.models import Produto, ConfiguracaoSite, Usuario
"""

from app.models.produto import Produto
from app.models.configuracao import ConfiguracaoSite
from app.models.usuario import Usuario
from app.models.pedido import Pedido, ItemPedido

__all__ = ["Produto", "ConfiguracaoSite", "Usuario", "Pedido", "ItemPedido"]
