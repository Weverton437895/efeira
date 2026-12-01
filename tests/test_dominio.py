"""Testes unitários das regras de negócio."""

import pytest

from app import dominio


@pytest.mark.parametrize(
    "entrada, esperado",
    [
        ("Maçã", "maca"),
        ("PÃO de AÇÚCAR", "pao de acucar"),
        ("banana", "banana"),
        ("", ""),
    ],
)
def test_normalizar_remove_acentos_e_maiusculas(entrada, esperado):
    assert dominio.normalizar(entrada) == esperado


@pytest.mark.parametrize(
    "valor, esperado",
    [
        (3, "R$ 3,00"),
        (9.9, "R$ 9,90"),
        (1234.5, "R$ 1.234,50"),
        (0, "R$ 0,00"),
    ],
)
def test_formatar_real(valor, esperado):
    assert dominio.formatar_real(valor) == esperado


def test_dados_tem_sete_dias(dados):
    assert [d["id"] for d in dados["DIAS"]] == ["dom", "seg", "ter", "qua", "qui", "sex", "sab"]


def test_dias_com_quantidade(dados):
    qtd = {d["id"]: d["qtd"] for d in dominio.dias_com_quantidade(dados)}
    assert qtd["dom"] == 2
    assert qtd["seg"] == 0  # segunda propositalmente sem feira
    assert sum(qtd.values()) == len(dados["FEIRAS"])


def test_dia_existe(dados):
    assert dominio.dia_existe(dados, "sab")
    assert not dominio.dia_existe(dados, "xyz")


def test_feiras_do_dia_retorna_so_o_dia_pedido(dados):
    feiras = dominio.feiras_do_dia(dados, "qua")
    assert {f["bairro"] for f in feiras} == {"Tupi", "Vila Mirim"}
    assert all(f["dia"] == "qua" for f in feiras)


def test_feiras_do_dia_sem_feira(dados):
    assert dominio.feiras_do_dia(dados, "seg") == []


def test_buscar_feira(dados):
    assert dominio.buscar_feira(dados, "f1")["bairro"] == "Boqueirão"
    assert dominio.buscar_feira(dados, "nao-existe") is None


def test_toda_barraca_das_feiras_existe(dados):
    for feira in dados["FEIRAS"]:
        for barraca_id in feira["barracas"]:
            assert barraca_id in dados["BARRACAS"], f"{barraca_id} em {feira['id']}"


def test_toda_barraca_tem_categoria_valida(dados):
    for barraca in dados["BARRACAS"].values():
        assert barraca["categoria"] in dados["CATEGORIAS"]


class TestBarracaCombina:
    def test_sem_filtro_combina(self, dados):
        assert dominio.barraca_combina(dados, dados["BARRACAS"]["b1"])

    def test_busca_por_produto_sem_acento(self, dados):
        assert dominio.barraca_combina(dados, dados["BARRACAS"]["b2"], busca="maca")

    def test_busca_por_nome_da_barraca(self, dados):
        assert dominio.barraca_combina(dados, dados["BARRACAS"]["b4"], busca="JAPA")

    def test_busca_por_nome_da_categoria(self, dados):
        assert dominio.barraca_combina(dados, dados["BARRACAS"]["b3"], busca="peixes")

    def test_busca_que_nao_combina(self, dados):
        assert not dominio.barraca_combina(dados, dados["BARRACAS"]["b1"], busca="camarão")

    def test_filtro_de_categoria(self, dados):
        barraca = dados["BARRACAS"]["b2"]  # frutas
        assert dominio.barraca_combina(dados, barraca, categoria="frutas")
        assert not dominio.barraca_combina(dados, barraca, categoria="peixes")

    def test_categoria_errada_ignora_busca(self, dados):
        barraca = dados["BARRACAS"]["b2"]
        assert not dominio.barraca_combina(dados, barraca, busca="banana", categoria="doces")


def test_barracas_da_feira_numera_e_alterna_lados(dados):
    feira = dominio.buscar_feira(dados, "f2")
    barracas = dominio.barracas_da_feira(dados, feira)
    assert [b["numero"] for b in barracas] == list(range(1, len(feira["barracas"]) + 1))
    assert [b["lado"] for b in barracas[:4]] == ["a", "b", "a", "b"]
    assert all(b["destaque"] for b in barracas)


def test_barracas_da_feira_destaca_busca(dados):
    feira = dominio.buscar_feira(dados, "f1")
    barracas = dominio.barracas_da_feira(dados, feira, busca="pastel")
    assert len(barracas) == len(feira["barracas"])  # o mapa continua completo
    assert [b["id"] for b in barracas if b["destaque"]] == ["b4"]


def test_detalhe_barraca(dados):
    detalhe = dominio.detalhe_barraca(dados, "b13")
    assert detalhe["nome"] == "Raízes & Mandioca"
    assert detalhe["categoria"] == "Legumes"
    assert detalhe["produtos"][0] == {
        "nome": "Mandioca (kg)",
        "preco": 6.99,
        "preco_formatado": "R$ 6,99",
    }
    assert detalhe["pagamentos"] == {
        "Dinheiro": True,
        "Pix": False,
        "Débito": False,
        "Crédito": False,
    }


def test_detalhe_barraca_inexistente(dados):
    assert dominio.detalhe_barraca(dados, "b999") is None
