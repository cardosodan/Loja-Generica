"""
Script de seed: popula o banco com dados de exemplo, para testar o
template rapidamente logo apos instalar.

O que este script faz:
  1. Cria as tabelas do banco (caso ainda nao existam).
  2. Cria a configuracao padrao do site (ConfiguracaoSite), se nao existir.
  3. Cria o usuario administrador inicial, usando ADMIN_USERNAME e
     ADMIN_PASSWORD do arquivo .env (se o usuario ja existir, nao faz nada).
  4. Cria 3 produtos de exemplo, apenas se a tabela de produtos estiver vazia.

Uso:
    python scripts/seed.py
"""

import os
import sys

# Permite rodar "python scripts/seed.py" a partir da raiz do projeto
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db
from app.models import Produto, ConfiguracaoSite, Usuario


def rodar_seed():
    app = create_app()

    with app.app_context():
        db.create_all()

        # --- Configuracao padrao do site ---
        config = ConfiguracaoSite.obter()
        if not config.nome_empresa or config.nome_empresa == "Minha Empresa":
            config.nome_empresa = "Mercado Exemplo Ltda"
            config.descricao_curta = (
                "O mercado de bairro com os melhores precos e atendimento "
                "que voce conhece pelo nome."
            )
            config.texto_sobre = (
                "O Mercado Exemplo esta na sua regiao ha mais de 10 anos, "
                "oferecendo produtos frescos e de qualidade todos os dias. "
                "Nosso compromisso e com o bom atendimento e o preco justo "
                "para toda a familia."
            )
            config.endereco = "Rua das Flores, 123 - Centro - Sua Cidade/UF"
            config.telefone = "(11) 1234-5678"
            config.whatsapp = "5511999998888"
            config.horario_funcionamento = (
                "Segunda a sabado: 7h as 20h\nDomingo: 8h as 13h"
            )
            config.mapa_embed_url = (
                "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d-1!2d0!3d0"
            )
            db.session.commit()
            print("Configuracao padrao do site criada.")
        else:
            print("Configuracao do site ja existia, nada foi alterado.")

        # --- Usuario administrador inicial ---
        admin_username = app.config["ADMIN_USERNAME"]
        admin_password = app.config["ADMIN_PASSWORD"]

        usuario_existente = Usuario.query.filter_by(username=admin_username).first()
        if usuario_existente is None:
            usuario = Usuario(username=admin_username)
            usuario.set_senha(admin_password)
            db.session.add(usuario)
            db.session.commit()
            print(f'Usuario administrador "{admin_username}" criado com sucesso.')
        else:
            print(f'Usuario administrador "{admin_username}" ja existia, nada foi alterado.')

        # --- Produtos de exemplo ---
        if Produto.query.count() == 0:
            produtos_exemplo = [
                Produto(
                    nome="Arroz Branco Tipo 1 - 5kg",
                    descricao="Pacote de arroz branco tipo 1, graos selecionados, 5kg.",
                    preco=24.90,
                    disponivel=True,
                ),
                Produto(
                    nome="Feijao Carioca - 1kg",
                    descricao="Feijao carioca de primeira qualidade, pacote de 1kg.",
                    preco=8.49,
                    disponivel=True,
                ),
                Produto(
                    nome="Oleo de Soja - 900ml",
                    descricao="Oleo de soja refinado, garrafa de 900ml.",
                    preco=7.99,
                    disponivel=False,
                ),
            ]
            db.session.add_all(produtos_exemplo)
            db.session.commit()
            print(f"{len(produtos_exemplo)} produtos de exemplo criados.")
        else:
            print("Ja existem produtos cadastrados, nenhum produto de exemplo foi criado.")

        print("\nSeed concluido!")
        print(f'Acesse /admin/login com o usuario "{admin_username}" e a senha definida em .env')


if __name__ == "__main__":
    rodar_seed()
