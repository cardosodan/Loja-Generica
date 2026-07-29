"""Model de Produto/Servico, exibido na pagina publica de Produtos."""

from datetime import datetime, timezone
from app.extensions import db


class Produto(db.Model):
    """Representa um produto ou servico oferecido pela empresa."""

    __tablename__ = "produtos"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text, nullable=True)

    # Numeric garante precisao exata para valores monetarios (evita erros
    # de arredondamento que aconteceriam usando Float).
    preco = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    # Nome do arquivo de imagem salvo em app/static/uploads/produtos/
    # Fica nulo se o produto ainda nao tem foto cadastrada.
    imagem = db.Column(db.String(255), nullable=True)

    # True = "em estoque" / disponivel. False = "esgotado".
    disponivel = db.Column(db.Boolean, default=True, nullable=False)

    criado_em = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    atualizado_em = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def preco_formatado(self):
        """Retorna o preco formatado como 'R$ 99,90' para exibir no site."""
        valor = f"{self.preco:,.2f}"
        # Troca separadores para o padrao brasileiro (1.234,56)
        valor = valor.replace(",", "X").replace(".", ",").replace("X", ".")
        return f"R$ {valor}"

    def __repr__(self):
        return f"<Produto {self.nome}>"
