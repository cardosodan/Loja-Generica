"""
Configuracao do Gunicorn para rodar a aplicacao em producao.

Uso:
    gunicorn -c gunicorn.conf.py wsgi:app

Ajuste os valores abaixo conforme os recursos do seu VPS (numero de
workers, portas, etc). Os valores padrao aqui servem bem para um VPS
pequeno (1-2 vCPUs), tipico para sites institucionais de pequenas empresas.
"""

import multiprocessing

# Endereco e porta onde o Gunicorn escuta. O Nginx (proxy reverso) e quem
# fica exposto na porta 80/443 e repassa as requisicoes para ca.
bind = "127.0.0.1:8000"

# Numero de processos worker. Uma regra pratica comum e (2 x nucleos) + 1.
# Para sites pequenos, 2 a 3 workers ja costuma ser mais que suficiente.
workers = min(multiprocessing.cpu_count() * 2 + 1, 4)

# Tipo de worker. "sync" e o padrao e funciona bem para a maioria dos
# sites institucionais (sem WebSockets nem long-polling).
worker_class = "sync"

# Tempo maximo (segundos) que uma requisicao pode demorar antes do worker
# ser reiniciado. Evita que uma requisicao travada prenda o servidor.
timeout = 30

# Reinicia os workers periodicamente, para evitar vazamento de memoria
# acumulado ao longo de dias/semanas rodando.
max_requests = 1000
max_requests_jitter = 100

# Logs (ajuste os caminhos conforme sua estrutura de pastas no VPS)
accesslog = "-"   # "-" envia para stdout (systemd/journalctl capturam)
errorlog = "-"    # "-" envia para stderr (systemd/journalctl capturam)
loglevel = "info"
