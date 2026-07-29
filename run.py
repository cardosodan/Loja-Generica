"""
Ponto de entrada para rodar a aplicacao LOCALMENTE, em desenvolvimento.

Uso:
    python run.py

Ou, usando o comando padrao do Flask (equivalente):
    flask --app run run --debug
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
