"""Ponto de entrada para o Gunicorn (produção) e para rodar localmente."""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
