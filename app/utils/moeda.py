"""Formatacao de valores monetarios no padrao brasileiro (ex: 'R$ 1.234,56')."""


def formatar_moeda(valor):
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"
