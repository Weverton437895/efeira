"""Regras de negócio do é Feira!.

Mesma lógica que o front-end usa (app.js), agora em Python para poder
ser testada, medida (cobertura) e exposta pela API.
"""

import json
import unicodedata
from pathlib import Path

CAMINHO_DADOS = Path(__file__).parent / "data" / "dados.json"
FORMAS_PAGAMENTO = ["Dinheiro", "Pix", "Débito", "Crédito"]


def carregar_dados(caminho=CAMINHO_DADOS):
    """Lê o arquivo JSON com dias, categorias, barracas e feiras."""
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def normalizar(texto):
    """Minúsculas e sem acentos, para "maca" achar "Maçã"."""
    decomposto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def formatar_real(valor):
    """Formata um número como moeda brasileira: 1234.5 -> 'R$ 1.234,50'."""
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def dias_com_quantidade(dados):
    """Lista os dias da semana com a quantidade de feiras de cada um."""
    return [
        {**dia, "qtd": sum(1 for f in dados["FEIRAS"] if f["dia"] == dia["id"])}
        for dia in dados["DIAS"]
    ]


def dia_existe(dados, dia_id):
    return any(d["id"] == dia_id for d in dados["DIAS"])


def feiras_do_dia(dados, dia_id):
    """Feiras que acontecem no dia informado (ex.: 'dom')."""
    return [f for f in dados["FEIRAS"] if f["dia"] == dia_id]


def buscar_feira(dados, feira_id):
    """Retorna a feira pelo id ou None se não existir."""
    return next((f for f in dados["FEIRAS"] if f["id"] == feira_id), None)


def barraca_combina(dados, barraca, busca="", categoria="todas"):
    """Diz se a barraca passa no filtro de categoria e na busca por texto."""
    if categoria != "todas" and barraca["categoria"] != categoria:
        return False
    if not busca:
        return True
    termo = normalizar(busca)
    partes = [barraca["nome"], dados["CATEGORIAS"][barraca["categoria"]]["nome"]]
    partes += [produto[0] for produto in barraca["produtos"]]
    return termo in normalizar(" ".join(partes))


def barracas_da_feira(dados, feira, busca="", categoria="todas"):
    """Barracas na ordem da rua, com número, lado (a/b) e destaque."""
    resultado = []
    for indice, barraca_id in enumerate(feira["barracas"]):
        barraca = dados["BARRACAS"][barraca_id]
        resultado.append(
            {
                "id": barraca_id,
                "numero": indice + 1,
                "lado": "a" if indice % 2 == 0 else "b",
                "destaque": barraca_combina(dados, barraca, busca, categoria),
                **barraca,
            }
        )
    return resultado


def detalhe_barraca(dados, barraca_id):
    """Produtos com preço formatado e quais pagamentos a barraca aceita."""
    barraca = dados["BARRACAS"].get(barraca_id)
    if barraca is None:
        return None
    return {
        "id": barraca_id,
        "nome": barraca["nome"],
        "feirante": barraca["feirante"],
        "categoria": dados["CATEGORIAS"][barraca["categoria"]]["nome"],
        "produtos": [
            {"nome": nome, "preco": preco, "preco_formatado": formatar_real(preco)}
            for nome, preco in barraca["produtos"]
        ],
        "pagamentos": {p: p in barraca["pagamentos"] for p in FORMAS_PAGAMENTO},
    }
