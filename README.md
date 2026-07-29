# Loja Genérica — Template de Site Institucional + Painel Administrativo

Template completo e reutilizável para sites institucionais de pequenas
empresas (mercados, lojas, prestadores de servico), com painel
administrativo para o proprio cliente (ou voce) gerenciar produtos,
textos e imagens sem mexer em codigo. Inclui carrinho de compras e
checkout: o cliente monta o pedido, preenche entrega e forma de
pagamento, e a loja recebe um aviso por e-mail com tudo pronto (ver
secao 2.6).

## 🌐 Demo ao vivo

**[Acesse a demonstração aqui](#)** _(link será preenchido após o deploy)_

Este repositório ("Loja Genérica") é a instância pública de demonstração
do template, pensada para mostrar a compradores um exemplo completo e
funcional (catálogo, carrinho, checkout e painel administrativo). Na
demo, o envio de e-mail de aviso de pedido fica desativado por padrão
(`MAIL_SERVER` em branco) — os pedidos continuam sendo salvos
normalmente e aparecem em **Admin > Pedidos**.

Pra clonar este mesmo template pra um cliente novo (site próprio, banco
próprio), ver seção "2.6. Novo banco por cliente" abaixo.

## Stack

- **Backend:** Python + Flask (organizado em blueprints)
- **Banco de dados:** SQLite + SQLAlchemy (com Flask-Migrate para versionar o schema)
- **Frontend:** HTML + CSS + JavaScript puro, responsivo (mobile-first), sem framework JS
- **Autenticacao:** Flask-Login, senha com hash (Werkzeug)
- **Formularios/CSRF:** Flask-WTF
- **Producao:** Gunicorn + Nginx + systemd

## Estrutura do projeto

```
loja_generica/
├── app/
│   ├── blueprints/
│   │   ├── public/        # rotas do site publico (inicio, sobre, produtos, carrinho, checkout, contato)
│   │   ├── admin/         # rotas do painel administrativo (protegidas por login)
│   │   └── auth/          # login/logout
│   ├── models/             # Produto, ConfiguracaoSite, Usuario, Pedido/ItemPedido (SQLAlchemy)
│   ├── templates/
│   │   ├── public/         # paginas do site (inclui carrinho.html, checkout.html, pedido_confirmacao.html)
│   │   ├── admin/          # paginas do painel (inclui pedidos_lista.html, pedido_detalhe.html)
│   │   └── auth/           # tela de login
│   ├── static/
│   │   ├── css/style.css   # ARQUIVO CENTRAL DE CORES/FONTES (customizacao rapida)
│   │   ├── js/main.js      # menu mobile, confirmacoes, preview de imagem, toggle do campo "troco"
│   │   ├── img/             # placeholders (logo/banner/produto sem foto)
│   │   └── uploads/         # imagens enviadas pelo painel (produtos/ e site/)
│   ├── utils/
│   │   ├── uploads.py       # validacao e sanitizacao segura de upload de imagens
│   │   ├── carrinho.py      # carrinho de compras guardado na sessao do navegador
│   │   ├── email.py         # envio do e-mail de aviso de novo pedido para a loja
│   │   └── moeda.py         # formatacao de valores em R$ (usado tambem como filtro Jinja "moeda")
│   ├── forms.py             # formularios (Flask-WTF)
│   └── extensions.py        # instancias das extensoes Flask (inclui Flask-Mail)
├── migrations/               # historico de migrations (Flask-Migrate/Alembic)
├── scripts/
│   ├── seed.py               # popula o banco com dados de exemplo
│   ├── criar_admin.py        # cria/reseta um usuario administrador
│   ├── backup_banco.py       # backup do banco SQLite com timestamp
│   └── restaurar_backup.py   # restaura um backup
├── deploy/
│   ├── nginx.exemplo.conf
│   └── loja-generica.exemplo.service
├── config.py                  # configuracoes (le variaveis do .env)
├── gunicorn.conf.py            # configuracao do Gunicorn (producao)
├── run.py                      # entrada para rodar localmente (flask run / python run.py)
├── wsgi.py                      # entrada usada pelo Gunicorn em producao
├── requirements.txt
└── .env.example
```

---

## 1. Como rodar o projeto localmente (do zero)

Pre-requisito: Python 3.10+ instalado.

### Windows (PowerShell)

```powershell
# 1. Entre na pasta do projeto
cd caminho\para\loja_generica

# 2. Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# 3. Instale as dependencias
pip install -r requirements.txt

# 4. Copie o arquivo de variaveis de ambiente e ajuste os valores
copy .env.example .env
# Abra o .env e troque SECRET_KEY e ADMIN_PASSWORD (veja secao 4 abaixo)

# 5. Crie o banco de dados (aplica as migrations)
$env:FLASK_APP = "run.py"
flask db upgrade

# 6. (Opcional, mas recomendado na primeira vez) Popule com dados de exemplo
python scripts\seed.py

# 7. Rode o servidor de desenvolvimento
python run.py
```

### Linux / macOS

```bash
cd caminho/para/loja_generica

python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# edite o .env com um editor de texto e ajuste SECRET_KEY e ADMIN_PASSWORD

export FLASK_APP=run.py
flask db upgrade

python scripts/seed.py

python run.py
```

Depois disso, acesse:
- Site publico: http://127.0.0.1:5000/
- Painel administrativo: http://127.0.0.1:5000/admin/login
  - Usuario/senha: os valores definidos em `ADMIN_USERNAME` / `ADMIN_PASSWORD` no `.env` (o script de seed cria esse usuario automaticamente).

> **Nota:** o Gunicorn (listado no `requirements.txt`) e usado apenas em producao
> (Linux). No Windows, use sempre `python run.py` para desenvolvimento local.

---

## 2. Como customizar para um cliente novo

Voce **nao precisa mexer em codigo** para trocar produtos e textos — isso e
feito pelo painel (`/admin`). Mas alguns itens de identidade valem a pena
ajustar direto nos arquivos, antes de entregar para um cliente novo:

### 2.1. Cores e fontes (customizacao rapida, 1 arquivo so)

Edite `app/static/css/style.css`, bloco `:root` no topo do arquivo:

```css
:root {
  --cor-primaria: #1a73e8;      /* cor principal (botoes, links, precos) */
  --cor-primaria-escura: #174ea6;
  --cor-secundaria: #ff9800;
  --fonte-principal: "Segoe UI", Arial, Helvetica, sans-serif;
  ...
}
```

Alternativa sem mexer em codigo: no painel, em **Configuracoes do site**, os
campos "Cor primaria" e "Cor secundaria" sobrescrevem essas variaveis
automaticamente (util para deixar o proprio cliente trocar a cor, ou para
voce customizar rapido sem editar CSS).

### 2.2. Nome da empresa, logo, banner e textos institucionais

Tudo isso fica na tabela `ConfiguracaoSite`, editavel em
**Painel > Configuracoes do site**:

- Nome da empresa
- Logo e banner (upload de imagem)
- Descricao curta (pagina inicial)
- Texto da pagina "Sobre"
- Endereco, telefone, WhatsApp, horario de funcionamento
- URL do mapa do Google (Maps > Compartilhar > Incorporar mapa > copiar a URL do `src`)

Para ja entregar o site com esses dados preenchidos (em vez do cliente
preencher na mao), edite os valores padrao em `scripts/seed.py` (funcao
`rodar_seed`) antes de rodar `python scripts/seed.py` num banco novo.

### 2.3. Produtos/servicos

Cadastre pelo painel (**Produtos > Novo produto/servico**), ou edite os
produtos de exemplo em `scripts/seed.py` para ja entregar com o catalogo
inicial do cliente.

### 2.4. Favicon / placeholders

Os arquivos em `app/static/img/` (`logo-padrao.svg`, `banner-padrao.svg`,
`produto-sem-foto.svg`) sao usados enquanto o cliente nao envia uma imagem
propria pelo painel. Pode trocar por versoes de marca branca, se quiser.

### 2.5. Pedidos (carrinho + checkout) e aviso por e-mail

Cada produto disponivel mostra um botao "Adicionar ao carrinho" na pagina
publica de Produtos. O cliente monta o carrinho (guardado na sessao do
navegador, sem precisar de login), revisa em **/carrinho** e finaliza em
**/checkout**, preenchendo nome, telefone, CEP (opcional), rua, numero,
bairro, complemento e forma de pagamento (dinheiro na entrega, cartao na
entrega ou Pix). Nao existe campo de cidade — a entrega e sempre na mesma
cidade do estabelecimento, entao pedir isso seria redundante. O campo de
telefone e formatado sozinho enquanto o cliente digita —
`(DDD) NUMERO-NUMERO` — e o servidor recusa qualquer numero fora desse
formato, mesmo se o JavaScript estiver desligado no navegador. Ao
preencher os 8 digitos do CEP, rua e bairro sao preenchidos sozinhos via
[ViaCEP](https://viacep.com.br) (API publica gratuita, sem chave) — se o
CEP for invalido ou o servico estiver fora do ar, a falha e silenciosa e o
cliente continua podendo preencher esses campos na mao.

Ao confirmar, o pedido e salvo no banco (visivel em **Admin > Pedidos**,
com contador de pedidos novos no menu e no dashboard) **e** um e-mail com
todos os detalhes (cliente, entrega, pagamento e itens) e enviado para o
endereco configurado em **Admin > Configuracoes > "E-mail para receber
avisos de novo pedido"**.

Em **Admin > Pedidos** (na lista e no detalhe de cada pedido), o admin tem
3 atalhos prontos pra agir no pedido sem digitar nada: **WhatsApp** (abre
uma conversa direto com o numero do cliente), **Ligar** (link `tel:`, liga
direto pelo navegador/celular) e **Ver no Google Maps** (usa CEP + rua +
numero + bairro do pedido pra abrir a busca do endereco pronta no mapa).
Os mesmos links de WhatsApp e do Maps tambem vao no corpo do e-mail de
aviso.

O envio de e-mail depende de um servidor SMTP configurado no `.env`
(`MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD` — ver secao 4
abaixo). **Se o SMTP nao estiver configurado, ou o envio falhar por
qualquer motivo, o pedido continua sendo salvo normalmente** — o e-mail e
so um aviso extra, o painel administrativo (**Admin > Pedidos**) e sempre
a fonte confiavel de todos os pedidos recebidos.

Forma mais simples e gratuita de configurar o envio (conta Gmail):

1. Ative a verificacao em 2 etapas na conta Google que vai enviar os avisos.
2. Crie uma "senha de app" em `myaccount.google.com/apppasswords`.
3. No `.env`, use essa senha de app (nao a senha normal) em `MAIL_PASSWORD`,
   e o e-mail da conta em `MAIL_USERNAME`.

### 2.6. Novo banco por cliente

Cada cliente deve ter seu **proprio banco SQLite** (nao reaproveite o mesmo
arquivo `.db` entre clientes diferentes). O fluxo recomendado por cliente
novo:

```bash
# copie o projeto para uma pasta nova por cliente
cp -r loja_generica site-cliente-fulano
cd site-cliente-fulano

# gere um novo .env (SECRET_KEY e senha proprios!)
cp .env.example .env

flask db upgrade
python scripts/seed.py   # ou cadastre manualmente pelo painel
```

---

## 3. Como criar o primeiro usuario admin

O jeito mais simples e via `scripts/seed.py`, que cria o usuario definido em
`ADMIN_USERNAME`/`ADMIN_PASSWORD` do `.env` (mas so cadastra produtos de
exemplo se o banco estiver vazio).

Se preferir criar (ou resetar a senha de) um usuario especifico a qualquer
momento, use:

```bash
python scripts/criar_admin.py
# vai perguntar o usuario e a senha (senha nao aparece na tela)
```

Ou de forma nao-interativa (por exemplo, num script de deploy automatizado):

```bash
python scripts/criar_admin.py --username admin --password "SenhaForte123!"
```

Se o usuario informado ja existir, o script apenas atualiza a senha dele.

Depois de criado, o admin tambem pode trocar a propria senha pelo painel,
em **Painel > Trocar senha**.

---

## 4. Variaveis de ambiente (.env)

Copie `.env.example` para `.env` e ajuste:

| Variavel | Para que serve |
|---|---|
| `SECRET_KEY` | Chave usada pelo Flask para sessao/CSRF. Gere uma unica por cliente com `python -c "import secrets; print(secrets.token_hex(32))"` |
| `FLASK_ENV` | `development` (local) ou `production` (VPS) |
| `DATABASE_URL` | Conexao do banco. Padrao: SQLite na raiz do projeto (`site.db`) |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | Usadas pelo `scripts/seed.py` para criar o admin inicial |
| `MAX_CONTENT_LENGTH` | Tamanho maximo de upload, em bytes (padrao 5MB) |
| `MAIL_SERVER` / `MAIL_PORT` / `MAIL_USE_TLS` / `MAIL_USERNAME` / `MAIL_PASSWORD` | Servidor SMTP que envia o aviso de novo pedido (ver secao 2.5). Deixe `MAIL_SERVER` em branco para desativar o envio — os pedidos continuam salvos normalmente |

**Nunca versione o arquivo `.env`** (ele ja esta no `.gitignore`). Cada
cliente/ambiente deve ter o seu proprio, com uma `SECRET_KEY` e senha unicas.

---

## 5. Deploy em um VPS (Ubuntu/Debian) — Gunicorn + Nginx + systemd + Certbot

Estes passos assumem um VPS Ubuntu/Debian limpo, com um dominio ja
apontando para o IP do servidor.

### 5.1. Preparar o servidor

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-venv python3-pip nginx git
```

Crie um usuario dedicado para rodar a aplicacao (evite rodar como root):

```bash
sudo adduser --disabled-password --gecos "" siteapp
sudo su - siteapp
```

### 5.2. Enviar o projeto para o servidor

Envie os arquivos (via `git clone`, `scp` ou `rsync`) para, por exemplo,
`/home/siteapp/site-cliente`. Nao envie a pasta `venv/` nem o `.env` local —
eles serao recriados no servidor.

### 5.3. Instalar o projeto no servidor

```bash
cd /home/siteapp/site-cliente
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
nano .env   # ajuste SECRET_KEY (gere uma nova!), FLASK_ENV=production, ADMIN_PASSWORD, etc.

export FLASK_APP=run.py
flask db upgrade
python scripts/criar_admin.py --username admin --password "SenhaForte123!"
```

Teste rapido com o Gunicorn diretamente (ainda sem Nginx/systemd):

```bash
gunicorn -c gunicorn.conf.py wsgi:app
# Ctrl+C para parar depois de confirmar que sobe sem erro
```

### 5.4. Configurar o systemd (para reiniciar sozinho se cair)

Saia do usuario `siteapp` (volte a ter um usuario com sudo) e copie o
arquivo de exemplo:

```bash
exit  # volta pro seu usuario com sudo
sudo cp /home/siteapp/site-cliente/deploy/loja-generica.exemplo.service /etc/systemd/system/loja-generica.service
sudo nano /etc/systemd/system/loja-generica.service
```

Ajuste `User`, `Group`, `WorkingDirectory` e `ExecStart` para os caminhos
reais do seu servidor (o arquivo de exemplo tem comentarios explicando cada
linha). Depois:

```bash
sudo systemctl daemon-reload
sudo systemctl enable loja-generica
sudo systemctl start loja-generica
sudo systemctl status loja-generica     # confirma que esta "active (running)"
sudo journalctl -u loja-generica -f     # acompanha os logs em tempo real
```

### 5.5. Configurar o Nginx (proxy reverso)

```bash
sudo cp /home/siteapp/site-cliente/deploy/nginx.exemplo.conf /etc/nginx/sites-available/seusite.com.br
sudo nano /etc/nginx/sites-available/seusite.com.br
# troque "seusite.com.br" pelo dominio real e "/caminho/do/projeto" pelo caminho real

sudo ln -s /etc/nginx/sites-available/seusite.com.br /etc/nginx/sites-enabled/
sudo nginx -t          # testa a configuracao antes de aplicar
sudo systemctl reload nginx
```

Nesse ponto o site ja deve estar acessivel via `http://seusite.com.br`.

### 5.6. HTTPS com Certbot (Let's Encrypt)

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d seusite.com.br -d www.seusite.com.br
```

O Certbot edita a configuracao do Nginx automaticamente para servir HTTPS e
configura a renovacao automatica do certificado. Para confirmar que a
renovacao automatica esta funcionando:

```bash
sudo certbot renew --dry-run
```

### 5.7. Atualizando o site depois do deploy

```bash
sudo su - siteapp
cd /home/siteapp/site-cliente
source venv/bin/activate
git pull                      # ou reenvie os arquivos atualizados
pip install -r requirements.txt
flask db upgrade              # aplica migrations novas, se houver
exit
sudo systemctl restart loja-generica
```

---

## 6. Backup e restauracao do banco de dados

### 6.1. Backup manual

```bash
python scripts/backup_banco.py
```

Isso copia o `site.db` atual para `backups/site_AAAA-MM-DD_HH-MM-SS.db`.
Backups com mais de 30 dias sao apagados automaticamente pelo proprio
script (ajuste `RETENCAO_DIAS` em `scripts/backup_banco.py` se quiser outro
prazo).

### 6.2. Backup automatico via cron (no VPS)

Edite o crontab do usuario que roda a aplicacao:

```bash
crontab -e
```

E adicione uma linha para rodar todo dia as 3h da manha:

```
0 3 * * * cd /home/siteapp/site-cliente && /home/siteapp/site-cliente/venv/bin/python scripts/backup_banco.py >> backups/backup.log 2>&1
```

### 6.3. Restaurar um backup

**Pare a aplicacao antes de restaurar** (`sudo systemctl stop loja-generica`
no VPS, ou feche o `python run.py` localmente), para evitar escritas
simultaneas no banco durante a restauracao:

```bash
python scripts/restaurar_backup.py backups/site_2026-07-18_14-30-00.db
```

O script pede confirmacao, cria uma copia extra de seguranca do banco atual
(`backups/antes-de-restaurar_<data>.db`) e so entao substitui o arquivo.
Depois, reinicie a aplicacao (`sudo systemctl start loja-generica`).

---

## 7. Seguranca implementada

- **CSRF:** todos os formularios usam Flask-WTF, que gera e valida um token
  automaticamente.
- **Senhas:** nunca armazenadas em texto puro — sempre com hash
  (`werkzeug.security.generate_password_hash`).
- **Upload de imagens** (`app/utils/uploads.py`): valida a extensao, confere
  com a biblioteca Pillow que o arquivo e realmente uma imagem valida (nao
  apenas um arquivo malicioso renomeado), re-codifica a imagem (removendo
  metadados/EXIF e qualquer payload escondido) e salva com um nome aleatorio
  novo (evita sobrescrever arquivos e ataques de path traversal).
- **Tamanho de upload** limitado por `MAX_CONTENT_LENGTH` (padrao 5MB).
- **Rotas administrativas:** todas usam `@login_required` do Flask-Login —
  nenhuma acao de escrita (criar/editar/excluir produto, mudar
  configuracoes) e acessivel sem login.
- **Cookies de sessao seguros em producao:** `SESSION_COOKIE_SECURE=True`
  quando `FLASK_ENV=production` (exige HTTPS).
- **Pagina de confirmacao de pedido:** so mostra os dados de um pedido para
  quem acabou de finaliza-lo naquela mesma sessao — evita que alguem
  descubra o numero de outro pedido na URL e veja o nome/endereco/telefone
  de outro cliente.
- **Preco do pedido sempre calculado no servidor:** o checkout re-consulta o
  preco atual de cada produto no banco no momento de salvar o pedido (nunca
  confia em um valor vindo do navegador), e produtos excluidos ou marcados
  como esgotados entre a montagem do carrinho e o checkout sao removidos
  automaticamente antes de fechar o pedido.

---

## 8. Comandos uteis do dia a dia

```bash
# Rodar localmente
python run.py

# Criar uma nova migration depois de alterar um model
flask db migrate -m "descricao da mudanca"
flask db upgrade

# Resetar a senha do admin
python scripts/criar_admin.py --username admin --password "NovaSenha123!"

# Backup manual do banco
python scripts/backup_banco.py
```
