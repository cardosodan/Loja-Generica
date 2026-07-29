"""
Formularios da aplicacao, usando Flask-WTF.

O Flask-WTF adiciona automaticamente protecao contra CSRF (Cross-Site
Request Forgery) em todo formulario renderizado com {{ form.hidden_tag() }}
no template, entao nao precisamos nos preocupar com isso manualmente.
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileSize
from wtforms import (
    StringField,
    TextAreaField,
    DecimalField,
    BooleanField,
    PasswordField,
    SelectField,
    SubmitField,
)
from wtforms.validators import DataRequired, Optional, NumberRange, Length, Regexp

# Extensoes aceitas nos campos de upload (mesma lista de config.py, repetida
# aqui em formato de lista pois e assim que o validador FileAllowed espera).
EXTENSOES_IMAGEM = ["png", "jpg", "jpeg", "webp", "gif"]

# Tamanho maximo por arquivo enviado pelo formulario (5 MB)
TAMANHO_MAXIMO_MB = 5


class LoginForm(FlaskForm):
    """Formulario de login do painel administrativo."""

    username = StringField("Usuario", validators=[DataRequired(), Length(max=80)])
    password = PasswordField("Senha", validators=[DataRequired()])
    submit = SubmitField("Entrar")


class ProdutoForm(FlaskForm):
    """Formulario de cadastro/edicao de produto ou servico."""

    nome = StringField("Nome", validators=[DataRequired(), Length(max=120)])
    descricao = TextAreaField("Descricao", validators=[Optional(), Length(max=4000)])
    preco = DecimalField(
        "Preco (R$)",
        validators=[DataRequired(), NumberRange(min=0, message="O preco nao pode ser negativo.")],
        places=2,
    )
    disponivel = BooleanField("Disponivel (em estoque)", default=True)
    imagem = FileField(
        "Foto do produto",
        validators=[
            Optional(),
            FileAllowed(EXTENSOES_IMAGEM, "Envie apenas imagens (png, jpg, jpeg, webp ou gif)."),
            FileSize(
                max_size=TAMANHO_MAXIMO_MB * 1024 * 1024,
                message=f"A imagem deve ter no maximo {TAMANHO_MAXIMO_MB}MB.",
            ),
        ],
    )
    submit = SubmitField("Salvar")


class ConfiguracaoForm(FlaskForm):
    """Formulario de edicao dos textos institucionais, contato e cores do site."""

    # Identidade
    nome_empresa = StringField("Nome da empresa", validators=[DataRequired(), Length(max=150)])
    logo = FileField(
        "Logo",
        validators=[
            Optional(),
            FileAllowed(EXTENSOES_IMAGEM, "Envie apenas imagens (png, jpg, jpeg, webp ou gif)."),
            FileSize(max_size=TAMANHO_MAXIMO_MB * 1024 * 1024,
                      message=f"A imagem deve ter no maximo {TAMANHO_MAXIMO_MB}MB."),
        ],
    )
    banner = FileField(
        "Banner (imagem de destaque da pagina inicial)",
        validators=[
            Optional(),
            FileAllowed(EXTENSOES_IMAGEM, "Envie apenas imagens (png, jpg, jpeg, webp ou gif)."),
            FileSize(max_size=TAMANHO_MAXIMO_MB * 1024 * 1024,
                      message=f"A imagem deve ter no maximo {TAMANHO_MAXIMO_MB}MB."),
        ],
    )

    # Pagina inicial / sobre
    descricao_curta = TextAreaField("Descricao curta (aparece na pagina inicial)",
                                     validators=[Optional(), Length(max=500)])
    texto_sobre = TextAreaField("Texto da pagina 'Sobre'", validators=[Optional(), Length(max=8000)])

    # Contato
    endereco = StringField("Endereco", validators=[Optional(), Length(max=255)])
    telefone = StringField("Telefone", validators=[Optional(), Length(max=30)])
    whatsapp = StringField(
        "WhatsApp (somente numeros, com DDI e DDD. Ex: 5511999998888)",
        validators=[
            Optional(),
            Regexp(r"^\d{0,15}$", message="Use somente numeros, sem espacos, parenteses ou traco."),
        ],
    )
    horario_funcionamento = TextAreaField("Horario de funcionamento", validators=[Optional(), Length(max=1000)])
    mapa_embed_url = StringField(
        "URL do mapa (Google Maps > Compartilhar > Incorporar mapa > copiar o link do 'src')",
        validators=[
            Optional(),
            Length(max=500),
            Regexp(
                r"^https://www\.google\.com/maps/embed.*$",
                message="Cole a URL de incorporacao do Google Maps (comeca com https://www.google.com/maps/embed).",
            ),
        ],
    )

    # Pedidos
    email_pedidos = StringField(
        "E-mail para receber avisos de novo pedido",
        validators=[
            Optional(),
            Length(max=150),
            Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Informe um e-mail valido."),
        ],
    )
    whatsapp_entregador_padrao = StringField(
        "WhatsApp padrao do entregador (opcional)",
        validators=[
            Optional(),
            Regexp(
                r"^\(\d{2}\) \d{4,5}-\d{4}$",
                message="Use o formato (DDD) numero, ex: (11) 98888-7777.",
            ),
        ],
    )

    # Cores (opcional)
    cor_primaria = StringField(
        "Cor primaria (opcional, formato hexadecimal, ex: #1a73e8)",
        validators=[Optional(), Regexp(r"^#[0-9A-Fa-f]{6}$", message="Use o formato hexadecimal, ex: #1a73e8.")],
    )
    cor_secundaria = StringField(
        "Cor secundaria (opcional, formato hexadecimal, ex: #ff9800)",
        validators=[Optional(), Regexp(r"^#[0-9A-Fa-f]{6}$", message="Use o formato hexadecimal, ex: #ff9800.")],
    )

    submit = SubmitField("Salvar configuracoes")


class PedidoForm(FlaskForm):
    """Formulario de checkout: dados de entrega e forma de pagamento do pedido."""

    nome = StringField("Nome completo", validators=[DataRequired(), Length(max=120)])
    telefone = StringField(
        "Telefone / WhatsApp para contato",
        validators=[
            DataRequired(),
            Length(max=20),
            Regexp(
                r"^\(\d{2}\) \d{4,5}-\d{4}$",
                message='Use o formato (DDD) numero, ex: (11) 98888-7777.',
            ),
        ],
    )
    # CEP opcional (nem todo cliente sabe de cabeca / entrega informal pode
    # nao ter um CEP preciso), mas ajuda bastante o admin a achar o endereco
    # no Google Maps -- ver Pedido.google_maps_link().
    cep = StringField(
        "CEP (opcional)",
        validators=[
            Optional(),
            Regexp(r"^\d{5}-?\d{3}$", message="Use o formato 00000-000."),
        ],
    )
    endereco = StringField("Rua / Avenida", validators=[DataRequired(), Length(max=255)])
    numero = StringField("Numero", validators=[DataRequired(), Length(max=20)])
    bairro = StringField("Bairro", validators=[DataRequired(), Length(max=120)])
    complemento = StringField(
        "Complemento / ponto de referencia",
        validators=[Optional(), Length(max=255)],
    )
    forma_pagamento = SelectField(
        "Forma de pagamento",
        choices=[
            ("dinheiro", "Dinheiro na entrega"),
            ("cartao", "Cartao na entrega"),
            ("pix", "Pix"),
        ],
        validators=[DataRequired()],
    )
    # Texto livre de proposito (ex: "troco para R$50", "nao precisa") em vez
    # de um campo numerico -- e so preenchido quando o pagamento e em
    # dinheiro, e um DecimalField vazio/opcional gera erro de validacao
    # espurio no WTForms quando o cliente nao escolhe essa forma de pagamento.
    troco_para = StringField(
        "Troco para quanto? (so p/ pagamento em dinheiro)",
        validators=[Optional(), Length(max=50)],
    )
    observacoes = TextAreaField("Observacoes (opcional)", validators=[Optional(), Length(max=1000)])
    submit = SubmitField("Confirmar pedido")


class TrocarSenhaForm(FlaskForm):
    """Formulario para o admin trocar a propria senha pelo painel."""

    senha_atual = PasswordField("Senha atual", validators=[DataRequired()])
    nova_senha = PasswordField("Nova senha", validators=[DataRequired(), Length(min=6, message="Use pelo menos 6 caracteres.")])
    confirmar_senha = PasswordField("Confirmar nova senha", validators=[DataRequired()])
    submit = SubmitField("Trocar senha")
