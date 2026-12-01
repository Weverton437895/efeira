import pytest

from app import create_app, dominio


@pytest.fixture
def dados():
    return dominio.carregar_dados()


@pytest.fixture
def client(dados):
    app = create_app(dados)
    app.config["TESTING"] = True
    return app.test_client()
