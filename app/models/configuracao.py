"""
Model de ConfiguracaoSite: guarda os textos institucionais, dados de
contato e (opcionalmente) as cores do site, tudo editavel pelo painel
administrativo sem precisar mexer em codigo.

Esta tabela funciona como um "singleton": sempre existe apenas 1 linha
(id fixo = 1), que representa a configuracao atual do site. O metodo
ConfiguracaoSite.obter() garante isso.
"""

from app.extensions import db


class ConfiguracaoSite(db.Model):
    __tablename__ = "configuracao_site"

    id = db.Column(db.Integer, primary_key=True)

    # --- Identidade da empresa ---
    nome_empresa = db.Column(db.String(150), nullable=False, default="Minha Empresa")
    logo = db.Column(db.String(255), nullable=True)  # arquivo em static/uploads/site/
    banner = db.Column(db.String(255), nullable=True)  # arquivo em static/uploads/site/

    # --- Pagina inicial ---
    descricao_curta = db.Column(
        db.Text,
        nullable=True,
        default="Descreva em uma ou duas frases o que a sua empresa faz.",
    )

    # --- Pagina "Sobre" ---
    texto_sobre = db.Column(
        db.Text,
        nullable=True,
        default="Conte a historia da empresa, missao, valores e diferenciais aqui.",
    )

    # --- Contato ---
    endereco = db.Column(db.String(255), nullable=True, default="")
    telefone = db.Column(db.String(30), nullable=True, default="")
    # Apenas numeros com DDI+DDD (ex: 5511999998888), usado para montar o link wa.me
    whatsapp = db.Column(db.String(30), nullable=True, default="")
    horario_funcionamento = db.Column(
        db.Text, nullable=True, default="Segunda a sexta, das 8h as 18h."
    )
    # URL do "src" do iframe do Google Maps (Google Maps > Compartilhar > Incorporar mapa)
    mapa_embed_url = db.Column(db.String(500), nullable=True, default="")

    # E-mail que recebe o aviso de cada novo pedido feito no site (carrinho +
    # checkout). Deixe em branco para nao receber avisos por e-mail -- os
    # pedidos continuam sempre visiveis em Admin > Pedidos independente disso.
    email_pedidos = db.Column(db.String(150), nullable=True, default="")

    # WhatsApp do entregador "de sempre", no mesmo formato digitado no
    # checkout -- "(DDD) NUMERO-NUMERO" (diferente do campo "whatsapp" da
    # empresa acima, que e so digitos). So preenche o campo por padrao na
    # tela de detalhe do pedido (Admin > Pedidos); o admin pode trocar por
    # outro numero ali mesmo, pedido a pedido, sem afetar essa configuracao.
    whatsapp_entregador_padrao = db.Column(db.String(20), nullable=True, default="")

    # --- Cores do site (opcional) ---
    # Se preenchido, sobrescreve as variaveis CSS padrao definidas em
    # app/static/css/style.css. Deixe em branco para usar as cores padrao
    # do arquivo CSS (forma mais simples de customizar por cliente).
    cor_primaria = db.Column(db.String(7), nullable=True, default="")
    cor_secundaria = db.Column(db.String(7), nullable=True, default="")

    @staticmethod
    def obter():
        """
        Retorna a (unica) linha de configuracao do site, criando uma com
        valores padrao caso ainda nao exista nenhuma (primeiro acesso).
        """
        config = ConfiguracaoSite.query.get(1)
        if config is None:
            config = ConfiguracaoSite(id=1)
            db.session.add(config)
            db.session.commit()
        return config

    def __repr__(self):
        return f"<ConfiguracaoSite {self.nome_empresa}>"
