"""
Envio do e-mail de aviso de novo pedido para o admin da loja.

O servidor SMTP (a caixa postal que ENVIA o aviso) fica configurado via
.env (MAIL_*, dado de infraestrutura -- ver config.py). O destinatario
(para ONDE o aviso vai) fica no painel administrativo, editavel pelo
proprio dono da loja em Admin > Configuracoes, sem precisar mexer em nada
tecnico.

Se o SMTP nao estiver configurado, ou o envio falhar por qualquer motivo
(senha errada, provedor fora do ar, etc), o pedido ja esta salvo no banco
e visivel em Admin > Pedidos -- o e-mail e um aviso extra, nunca o unico
lugar onde o pedido existe.
"""

from flask import current_app
from flask_mail import Message

from app.extensions import mail


def enviar_email_novo_pedido(pedido):
    from app.models import ConfiguracaoSite  # import tardio evita ciclo de import

    destinatario = (ConfiguracaoSite.obter().email_pedidos or "").strip()

    if not destinatario:
        current_app.logger.warning(
            "Pedido #%s salvo, mas nenhum 'E-mail para receber pedidos' foi configurado "
            "em Admin > Configuracoes -- nenhum aviso por e-mail foi enviado.",
            pedido.id,
        )
        return

    if not current_app.config.get("MAIL_SERVER"):
        current_app.logger.warning(
            "Pedido #%s salvo, mas o envio de e-mail (MAIL_SERVER) nao esta configurado "
            "no .env -- nenhum aviso por e-mail foi enviado.",
            pedido.id,
        )
        return

    corpo = _montar_corpo_email(pedido)

    mensagem = Message(
        subject=f"Novo pedido #{pedido.id} - {pedido.nome_cliente}",
        recipients=[destinatario],
        body=corpo,
    )

    try:
        mail.send(mensagem)
    except Exception:
        current_app.logger.exception(
            "Falha ao enviar o e-mail de aviso do pedido #%s. O pedido continua salvo "
            "normalmente e visivel em Admin > Pedidos.",
            pedido.id,
        )


def _montar_corpo_email(pedido):
    linhas = [
        f"Novo pedido #{pedido.id} recebido em {pedido.criado_em.strftime('%d/%m/%Y as %H:%M')}",
        "",
        "--- Cliente ---",
        f"Nome: {pedido.nome_cliente}",
        f"Telefone: {pedido.telefone_cliente}",
    ]

    if pedido.telefone_whatsapp_link():
        linhas.append(f"Chamar no WhatsApp: {pedido.telefone_whatsapp_link()}")

    linhas += [
        "",
        "--- Entrega ---",
    ]
    if pedido.cep:
        linhas.append(f"CEP: {pedido.cep}")
    linhas.append(f"Endereco: {pedido.endereco}, {pedido.numero}")
    linhas.append(f"Bairro: {pedido.bairro}")

    if pedido.complemento:
        linhas.append(f"Complemento: {pedido.complemento}")

    linhas.append(f"Ver no Google Maps: {pedido.google_maps_link()}")

    linhas += [
        "",
        "--- Pagamento ---",
        f"Forma de pagamento: {pedido.forma_pagamento_label()}",
    ]
    if pedido.troco_para:
        linhas.append(f"Troco para: {pedido.troco_para}")

    linhas += ["", "--- Itens do pedido ---"]
    for item in pedido.itens:
        linhas.append(
            f"{item.quantidade}x {item.nome_produto} ({item.preco_unitario_formatado()} cada) "
            f"= {item.subtotal_formatado()}"
        )

    linhas += ["", f"TOTAL DO PEDIDO: {pedido.total_formatado()}"]

    if pedido.observacoes:
        linhas += ["", "--- Observacoes do cliente ---", pedido.observacoes]

    linhas += ["", "Acesse o painel administrativo (Admin > Pedidos) para ver todos os detalhes."]

    return "\n".join(linhas)
